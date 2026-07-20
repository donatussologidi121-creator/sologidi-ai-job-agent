from __future__ import annotations

import html
import re
from datetime import datetime
from typing import Any

import httpx

from app.config import settings

TARGET_COUNTRIES = {
    "united kingdom": [
        "united kingdom",
        "uk",
        "england",
        "london",
        "manchester",
        "birmingham",
        "scotland",
        "wales",
    ],
    "canada": ["canada", "toronto", "vancouver", "montreal", "ottawa", "calgary"],
    "ireland": ["ireland", "dublin", "cork", "galway"],
    "switzerland": ["switzerland", "zurich", "geneva", "basel", "lausanne"],
    "united states": [
        "united states",
        "usa",
        "u.s.",
        "new york",
        "california",
        "san francisco",
        "seattle",
        "texas",
        "remote - us",
        "remote, us",
    ],
}

TARGET_ROLE_TERMS = [
    "country manager",
    "operations manager",
    "head of operations",
    "operations lead",
    "business operations",
    "strategy and operations",
    "strategy & operations",
    "customer experience manager",
    "customer success manager",
    "customer operations",
    "service delivery manager",
    "product operations",
    "ai operations",
    "artificial intelligence operations",
    "process improvement manager",
    "operational excellence",
    "fintech operations",
    "crypto operations",
    "payments operations",
]

EXCLUDED_TERMS = [
    "intern",
    "internship",
    "customer support agent",
    "customer service representative",
    "junior operations assistant",
]


def _clean_html(value: str | None) -> str:
    if not value:
        return ""
    value = html.unescape(value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def _detect_country(location: str) -> str | None:
    lower = location.lower()
    for country, signals in TARGET_COUNTRIES.items():
        if any(signal in lower for signal in signals):
            return country.title()
    if "remote" in lower:
        return "Remote"
    return None


def _matches_role(title: str, description: str) -> bool:
    text = f"{title} {description}".lower()
    if any(term in text for term in EXCLUDED_TERMS):
        return False
    title_lower = title.lower()
    return any(term in title_lower for term in TARGET_ROLE_TERMS)


async def fetch_board(board_token: str) -> list[dict[str, Any]]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
    params = {"content": "true"}
    async with httpx.AsyncClient(
        timeout=settings.greenhouse_request_timeout,
        follow_redirects=True,
        headers={"User-Agent": "SologidiJobAgent/1.0"},
    ) as client:
        response = await client.get(url, params=params)
        if response.status_code != 200:
            return []
        payload = response.json()

    jobs = []
    for item in payload.get("jobs", []):
        title = str(item.get("title", "")).strip()
        description = _clean_html(item.get("content"))
        location = str((item.get("location") or {}).get("name", "")).strip()
        country = _detect_country(location)

        if not country:
            continue
        if not _matches_role(title, description):
            continue

        updated_at = item.get("updated_at")
        posted_at = None
        if updated_at:
            try:
                posted_at = datetime.fromisoformat(
                    updated_at.replace("Z", "+00:00")
                ).replace(tzinfo=None)
            except ValueError:
                posted_at = None

        jobs.append(
            {
                "external_id": str(item.get("id")),
                "source": f"greenhouse:{board_token}",
                "title": title,
                "company": board_token.replace("-", " ").replace("_", " ").title(),
                "location": location,
                "country": country,
                "url": str(item.get("absolute_url", "")).strip(),
                "description": description,
                "salary_text": None,
                "sponsorship_text": _extract_sponsorship(description),
                "posted_at": posted_at,
            }
        )
    return jobs


def _extract_sponsorship(description: str) -> str | None:
    lower = description.lower()
    terms = [
        "visa sponsorship",
        "sponsorship available",
        "work permit",
        "employment permit",
        "critical skills permit",
        "h-1b",
        "h1b",
        "lmia",
        "relocation support",
        "must be authorized to work",
        "without sponsorship",
    ]
    hits = [term for term in terms if term in lower]
    return ", ".join(hits) if hits else None


async def discover_greenhouse_jobs() -> dict[str, Any]:
    tokens = [
        token.strip()
        for token in settings.greenhouse_board_tokens.split(",")
        if token.strip()
    ]
    discovered: list[dict[str, Any]] = []
    board_results: dict[str, int] = {}
    errors: list[str] = []

    for token in tokens:
        try:
            jobs = await fetch_board(token)
            discovered.extend(jobs)
            board_results[token] = len(jobs)
        except Exception as exc:
            errors.append(f"{token}: {type(exc).__name__}")
            board_results[token] = 0

    unique = {}
    for job in discovered:
        if job.get("url"):
            unique[job["url"]] = job

    return {
        "jobs": list(unique.values()),
        "boards_checked": len(tokens),
        "board_results": board_results,
        "errors": errors,
    }

from __future__ import annotations

import re
from pathlib import Path

from docx import Document

GENERATED_DIR = Path("generated").resolve()


def _clean(value: object) -> str:
    return " ".join(str(value or "").split())


def validate_verified_profile(profile: dict) -> None:
    identity = profile.get("identity") or {}
    if not _clean(identity.get("full_name")):
        raise ValueError("Verified profile must include identity.full_name")
    if not isinstance(profile.get("experience"), list):
        raise ValueError("Verified profile must include an experience list")


def _profile_facts(profile: dict) -> list[str]:
    facts = [_clean(item) for item in profile.get("professional_summary_facts", [])]
    for role in profile.get("experience", []):
        facts.extend(_clean(item) for item in role.get("achievements", []))
    return [fact for fact in facts if fact]


def _relevant_facts(profile: dict, analysis: dict, limit: int = 4) -> list[str]:
    facts = _profile_facts(profile)
    keywords = {
        word.lower()
        for item in analysis.get("ats_keywords", [])
        for word in re.findall(r"[A-Za-z0-9+.-]+", item)
    }
    ranked = sorted(
        enumerate(facts),
        key=lambda pair: (
            -sum(
                word.lower() in keywords
                for word in re.findall(r"[A-Za-z0-9+.-]+", pair[1])
            ),
            pair[0],
        ),
    )
    return [fact for _, fact in ranked[:limit]]


def create_outreach(profile: dict, job: dict, analysis: dict) -> dict[str, str]:
    validate_verified_profile(profile)
    identity = profile["identity"]
    name = _clean(identity["full_name"])
    title, company = _clean(job["title"]), _clean(job["company"])
    facts = _relevant_facts(profile, analysis, 2)
    evidence = " ".join(facts)
    recruiter_email = (
        f"Subject: Application for {title}\n\nDear Hiring Team,\n\n"
        f"I am interested in the {title} role at {company}. {evidence}\n\n"
        f"I would welcome a conversation about the role.\n\nKind regards,\n{name}"
    )
    linkedin = f"Hello, I am interested in the {title} role at {company}. {facts[0] if facts else ''} I would value the opportunity to connect. — {name}"
    introduction = f"I’m {name}, applying for the {title} role at {company}. {facts[0] if facts else ''}"
    return {
        "recruiter_email": recruiter_email,
        "linkedin_message": linkedin,
        "short_introduction": introduction,
    }


def create_application_documents(
    job_id: int, profile: dict, job: dict, analysis: dict
) -> tuple[str, str]:
    validate_verified_profile(profile)
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    identity = profile["identity"]
    relevant_facts = _relevant_facts(profile, analysis)

    cv = Document()
    cv.add_heading(_clean(identity["full_name"]), 0)
    cv.add_paragraph(_clean(identity.get("location")))
    cv.add_heading("Professional Summary", level=1)
    for fact in relevant_facts:
        cv.add_paragraph(fact)
    cv.add_heading("ATS Keywords for This Role", level=1)
    cv.add_paragraph(
        ", ".join(_clean(item) for item in analysis.get("ats_keywords", []))
    )
    cv.add_heading("Professional Experience", level=1)
    for role in profile.get("experience", []):
        cv.add_heading(
            f"{_clean(role.get('title'))} | {_clean(role.get('employer'))}", level=2
        )
        for achievement in role.get("achievements", []):
            cv.add_paragraph(_clean(achievement), style="List Bullet")
    cv_path = GENERATED_DIR / f"job_{job_id}_tailored_cv.docx"
    cv.save(cv_path)

    cover = Document()
    cover.add_heading(f"Application for {_clean(job['title'])}", 0)
    cover.add_paragraph("Dear Hiring Manager,")
    cover.add_paragraph(
        f"I am applying for the {_clean(job['title'])} position at {_clean(job['company'])}."
    )
    for fact in relevant_facts[:3]:
        cover.add_paragraph(fact)
    cover.add_paragraph(
        "I would welcome the opportunity to discuss how this verified experience relates to your requirements."
    )
    cover.add_paragraph(f"Sincerely,\n{_clean(identity['full_name'])}")
    cover_path = GENERATED_DIR / f"job_{job_id}_cover_letter.docx"
    cover.save(cover_path)
    return str(cv_path), str(cover_path)


def resolve_generated_document(path: str | None) -> Path:
    if not path:
        raise FileNotFoundError("Document has not been generated")
    resolved = Path(path).resolve()
    if GENERATED_DIR not in resolved.parents or resolved.suffix.lower() != ".docx":
        raise ValueError("Unsafe document path")
    if not resolved.is_file():
        raise FileNotFoundError("Generated document is missing")
    return resolved

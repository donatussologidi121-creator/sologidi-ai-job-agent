import json
from pydantic import ValidationError
from openai import OpenAI
from app.config import settings
from app.schemas import JobMatchResponse

SYSTEM_PROMPT = """
You are a rigorous recruitment analysis engine.
Use only verified facts from the candidate profile.
Never invent experience, qualifications, work authorisation, metrics or tools.
Return strict JSON with:
fit_score, recommendation, strengths, gaps, ats_keywords, sponsorship_risk, rationale.
Recommendations must be strong_match, good_match, possible_match or not_recommended.
Sponsorship risk must be low, medium, high or unknown.
"""


def parse_match_analysis(raw: str | dict) -> dict:
    payload = json.loads(raw) if isinstance(raw, str) else raw
    try:
        return JobMatchResponse.model_validate(payload).model_dump()
    except ValidationError as exc:
        raise ValueError(f"Invalid structured match analysis: {exc}") from exc


def analyse_job(profile: dict, job: dict) -> dict:
    if not settings.openai_api_key or settings.openai_api_key.startswith("replace_"):
        return parse_match_analysis(
            {
                "fit_score": 0,
                "recommendation": "configuration_required",
                "strengths": [],
                "gaps": ["OpenAI API key is not configured"],
                "ats_keywords": [],
                "sponsorship_risk": "unknown",
                "rationale": "Add a valid OpenAI API key to enable AI analysis.",
            }
        )

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.responses.create(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps({"profile": profile, "job": job})},
        ],
        text={"format": {"type": "json_object"}},
    )
    return parse_match_analysis(response.output_text)

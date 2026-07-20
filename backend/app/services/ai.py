import json
from openai import OpenAI
from app.config import settings

SYSTEM_PROMPT = '''
You are a rigorous recruitment analysis engine.
Use only verified facts from the candidate profile.
Never invent experience, qualifications, work authorisation, metrics or tools.
Return strict JSON with:
fit_score, recommendation, strengths, gaps, ats_keywords, sponsorship_risk, rationale.
'''

def analyse_job(profile: dict, job: dict) -> dict:
    if not settings.openai_api_key or settings.openai_api_key.startswith("replace_"):
        return {
            "fit_score": 0,
            "recommendation": "configuration_required",
            "strengths": [],
            "gaps": ["OpenAI API key is not configured"],
            "ats_keywords": [],
            "sponsorship_risk": "unknown",
            "rationale": "Add a valid OpenAI API key to enable AI analysis."
        }

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.responses.create(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps({"profile": profile, "job": job})
            }
        ],
        text={"format": {"type": "json_object"}}
    )
    return json.loads(response.output_text)

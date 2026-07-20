import pytest
from app.services.ai import parse_match_analysis


def test_structured_match_parser_accepts_valid_payload():
    result = parse_match_analysis(
        {
            "fit_score": 82,
            "recommendation": "good_match",
            "strengths": ["Operations"],
            "gaps": [],
            "ats_keywords": ["operations", "operations"],
            "sponsorship_risk": "unknown",
            "rationale": "Verified experience aligns.",
        }
    )
    assert result["fit_score"] == 82
    assert result["ats_keywords"] == ["operations"]


def test_structured_match_parser_rejects_invalid_score():
    with pytest.raises(ValueError):
        parse_match_analysis({"fit_score": 101, "recommendation": "yes"})

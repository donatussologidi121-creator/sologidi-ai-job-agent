from pathlib import Path
import pytest
from docx import Document

from app.services import documents

PROFILE = {
    "identity": {"full_name": "Verified Candidate", "location": "Lagos"},
    "professional_summary_facts": ["Led a verified operations programme."],
    "experience": [
        {
            "title": "Operations Lead",
            "employer": "Example Ltd",
            "achievements": ["Reduced verified processing time."],
        }
    ],
}
JOB = {"title": "Operations Manager", "company": "Example Co"}
ANALYSIS = {"strengths": ["Operations"], "ats_keywords": ["operations"]}


def test_documents_only_use_profile_facts(tmp_path, monkeypatch):
    monkeypatch.setattr(documents, "GENERATED_DIR", tmp_path.resolve())
    cv_path, cover_path = documents.create_application_documents(
        7, PROFILE, JOB, ANALYSIS
    )
    text = "\n".join(
        p.text for p in Document(cv_path).paragraphs + Document(cover_path).paragraphs
    )
    assert "Led a verified operations programme." in text
    assert "Reduced verified processing time." in text
    assert "unverified metric" not in text
    assert Path(cv_path).is_file() and Path(cover_path).is_file()


def test_profile_safeguard_rejects_missing_identity():
    with pytest.raises(ValueError):
        documents.validate_verified_profile({"experience": []})


def test_secure_document_path_rejects_outside_file(tmp_path, monkeypatch):
    generated = tmp_path / "generated"
    generated.mkdir()
    outside = tmp_path / "outside.docx"
    outside.write_bytes(b"x")
    monkeypatch.setattr(documents, "GENERATED_DIR", generated.resolve())
    with pytest.raises(ValueError):
        documents.resolve_generated_document(str(outside))

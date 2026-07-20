from pathlib import Path
from docx import Document

GENERATED_DIR = Path("generated")
GENERATED_DIR.mkdir(exist_ok=True)

def create_application_documents(job_id: int, profile: dict, job: dict, analysis: dict) -> tuple[str, str]:
    cv = Document()
    identity = profile.get("identity", {})
    cv.add_heading(identity.get("full_name", "Candidate"), 0)
    cv.add_paragraph(identity.get("location", ""))
    cv.add_heading("Professional Summary", level=1)
    for fact in profile.get("professional_summary_facts", []):
        cv.add_paragraph(fact)
    cv.add_heading("Relevant Strengths", level=1)
    for item in analysis.get("strengths", []):
        cv.add_paragraph(item, style="List Bullet")
    cv.add_heading("Professional Experience", level=1)
    for role in profile.get("experience", []):
        cv.add_heading(f"{role['title']} | {role['employer']}", level=2)
        for achievement in role.get("achievements", []):
            cv.add_paragraph(achievement, style="List Bullet")

    cv_path = GENERATED_DIR / f"job_{job_id}_tailored_cv.docx"
    cv.save(cv_path)

    cover = Document()
    cover.add_heading(f"Application for {job['title']}", 0)
    cover.add_paragraph(
        f"Dear Hiring Manager,\n\n"
        f"I am applying for the {job['title']} position at {job['company']}. "
        f"My background in operations leadership, fintech, customer experience, "
        f"process improvement and cross-functional team management aligns strongly "
        f"with the role.\n\n"
        f"I would welcome the opportunity to discuss how my experience can contribute "
        f"to your organisation.\n\nSincerely,\n{identity.get('full_name', '')}"
    )
    cover_path = GENERATED_DIR / f"job_{job_id}_cover_letter.docx"
    cover.save(cover_path)
    return str(cv_path), str(cover_path)

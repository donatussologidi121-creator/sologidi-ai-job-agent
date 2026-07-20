from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Application, CareerProfile, Job, JobMatch, User
from app.schemas import ApprovalRequest
from app.security import get_current_user
from app.services.documents import create_application_documents

router = APIRouter(prefix="/api/applications", tags=["applications"])

@router.get("")
def list_applications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Application).filter(Application.user_id == current_user.id).all()

@router.post("/prepare/{job_id}")
def prepare(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    job = db.get(Job, job_id)
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    match = (
        db.query(JobMatch)
        .filter(JobMatch.job_id == job_id, JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .first()
    )
    if not job or not profile or not match:
        raise HTTPException(status_code=400, detail="Job, profile or analysis missing")
    cv_path, cover_path = create_application_documents(
        job_id,
        profile.profile_json,
        {"title": job.title, "company": job.company},
        {"strengths": match.strengths},
    )
    application = Application(
        job_id=job.id,
        user_id=current_user.id,
        status="ready_for_review",
        tailored_cv_path=cv_path,
        cover_letter_path=cover_path,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application

@router.patch("/{application_id}/approval")
def approve(application_id: int, payload: ApprovalRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    application = db.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    application.approved = payload.approved
    application.notes = payload.notes
    application.status = "approved" if payload.approved else "needs_changes"
    db.commit()
    return application

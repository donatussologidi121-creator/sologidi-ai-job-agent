from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Application, CareerProfile, Job, JobMatch, User
from app.schemas import ApplicationStatusRequest, ApprovalRequest
from app.security import get_current_user
from app.services.documents import (
    create_application_documents,
    create_outreach,
    resolve_generated_document,
)
from app.services.workflow import transition_application

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.get("")
def list_applications(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return db.query(Application).filter(Application.user_id == current_user.id).all()


@router.post("/prepare/{job_id}")
def prepare(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.get(Job, job_id)
    profile = (
        db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    )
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
    outreach = create_outreach(
        profile.profile_json,
        {"title": job.title, "company": job.company},
        {
            "strengths": match.strengths,
            "ats_keywords": match.ats_keywords,
        },
    )
    application = (
        db.query(Application)
        .filter(Application.job_id == job.id, Application.user_id == current_user.id)
        .first()
    )
    if not application:
        application = Application(job_id=job.id, user_id=current_user.id)
        db.add(application)
    application.status = "ready_for_review"
    application.approved = False
    application.tailored_cv_path = cv_path
    application.cover_letter_path = cover_path
    application.recruiter_email = outreach["recruiter_email"]
    application.recruiter_message = outreach["linkedin_message"]
    application.linkedin_message = outreach["linkedin_message"]
    application.short_introduction = outreach["short_introduction"]
    application.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(application)
    return application


@router.patch("/{application_id}/approval")
def approve(
    application_id: int,
    payload: ApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = db.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    target = "approved" if payload.approved else "rejected"
    try:
        transition_application(application, target)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    application.notes = payload.notes
    application.updated_at = datetime.utcnow()
    db.commit()
    return application


@router.patch("/{application_id}/status")
def update_status(
    application_id: int,
    payload: ApplicationStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = db.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    try:
        transition_application(application, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    application.notes = (
        payload.notes if payload.notes is not None else application.notes
    )
    application.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(application)
    return application


@router.get("/{application_id}/documents/{kind}")
def download_document(
    application_id: int,
    kind: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = db.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    paths = {
        "cv": application.tailored_cv_path,
        "cover-letter": application.cover_letter_path,
    }
    if kind not in paths:
        raise HTTPException(status_code=404, detail="Unknown document type")
    try:
        path = resolve_generated_document(paths[kind])
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(
        path,
        filename=path.name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

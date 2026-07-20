from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Application, CareerProfile, Job, JobMatch, User
from app.security import hash_password
from app.services.ai import analyse_job
from app.services.documents import (
    create_application_documents,
    create_outreach,
    resolve_generated_document,
)
from app.services.workflow import transition_application
from app.sources.greenhouse import discover_greenhouse_jobs

router = APIRouter(prefix="/api/local", tags=["local-single-user"])


def require_local_mode():
    if not settings.local_single_user_mode:
        raise HTTPException(status_code=404, detail="Local mode is disabled")


def get_or_create_local_user(db: Session) -> User:
    user = db.query(User).filter(User.email == settings.local_user_email).first()
    if not user:
        user = User(
            email=settings.local_user_email,
            full_name="Sologidi",
            hashed_password=hash_password(settings.local_user_password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    if not profile:
        profile_path = (
            Path(__file__).resolve().parents[2] / "data" / "master_profile.json"
        )
        profile_data = json.loads(profile_path.read_text(encoding="utf-8"))
        db.add(CareerProfile(user_id=user.id, profile_json=profile_data))
        db.commit()
    return user


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    require_local_mode()
    user = get_or_create_local_user(db)
    jobs = db.query(Job).order_by(Job.discovered_at.desc()).limit(200).all()
    applications = (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .order_by(Application.created_at.desc())
        .limit(100)
        .all()
    )
    matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == user.id)
        .order_by(JobMatch.created_at.desc())
        .all()
    )
    latest_match = {}
    for match in matches:
        latest_match.setdefault(match.job_id, match)

    return {
        "jobs": [
            {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "country": job.country,
                "url": job.url,
                "source": job.source,
                "sponsorship_text": job.sponsorship_text,
                "fit_score": latest_match.get(job.id).fit_score
                if latest_match.get(job.id)
                else None,
                "recommendation": latest_match.get(job.id).recommendation
                if latest_match.get(job.id)
                else "new",
                "description": job.description,
            }
            for job in jobs
        ],
        "applications": [
            {
                "id": app.id,
                "job_id": app.job_id,
                "status": app.status,
                "approved": app.approved,
                "cv_path": app.tailored_cv_path,
                "cover_letter_path": app.cover_letter_path,
                "recruiter_email": app.recruiter_email,
                "linkedin_message": app.linkedin_message,
                "short_introduction": app.short_introduction,
                "notes": app.notes,
            }
            for app in applications
        ],
        "stats": {
            "jobs": len(jobs),
            "analysed": len(latest_match),
            "applications": len(applications),
            "approved": sum(1 for app in applications if app.approved),
        },
    }


@router.post("/discover/greenhouse")
async def discover(db: Session = Depends(get_db)):
    require_local_mode()
    get_or_create_local_user(db)
    result = await discover_greenhouse_jobs()
    inserted = 0
    skipped = 0

    for item in result["jobs"]:
        if not item.get("url"):
            skipped += 1
            continue
        existing = db.query(Job).filter(Job.url == item["url"]).first()
        if existing:
            skipped += 1
            continue
        db.add(Job(**item))
        inserted += 1

    db.commit()
    return {
        "inserted": inserted,
        "skipped": skipped,
        "boards_checked": result["boards_checked"],
        "board_results": result["board_results"],
        "errors": result["errors"],
    }


@router.post("/jobs/{job_id}/analyse")
def analyse_local_job(job_id: int, db: Session = Depends(get_db)):
    require_local_mode()
    user = get_or_create_local_user(db)
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    result = analyse_job(
        profile.profile_json,
        {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "country": job.country,
            "description": job.description,
            "sponsorship_text": job.sponsorship_text,
        },
    )
    match = (
        db.query(JobMatch)
        .filter(JobMatch.job_id == job.id, JobMatch.user_id == user.id)
        .first()
    )
    if match:
        for key, value in result.items():
            setattr(match, key, value)
    else:
        db.add(JobMatch(job_id=job.id, user_id=user.id, **result))
    db.commit()
    return result


@router.get("/jobs/{job_id}")
def job_detail(job_id: int, db: Session = Depends(get_db)):
    require_local_mode()
    user = get_or_create_local_user(db)
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    match = (
        db.query(JobMatch)
        .filter(JobMatch.job_id == job.id, JobMatch.user_id == user.id)
        .first()
    )
    return {"job": job, "analysis": match}


@router.post("/jobs/{job_id}/prepare")
def prepare_local_application(job_id: int, db: Session = Depends(get_db)):
    require_local_mode()
    user = get_or_create_local_user(db)
    job = db.get(Job, job_id)
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    match = (
        db.query(JobMatch)
        .filter(JobMatch.job_id == job_id, JobMatch.user_id == user.id)
        .first()
    )
    if not job or not profile or not match:
        raise HTTPException(
            status_code=400, detail="Job, verified profile or analysis missing"
        )
    job_data = {"title": job.title, "company": job.company}
    analysis = {"strengths": match.strengths, "ats_keywords": match.ats_keywords}
    cv_path, cover_path = create_application_documents(
        job.id, profile.profile_json, job_data, analysis
    )
    outreach = create_outreach(profile.profile_json, job_data, analysis)
    application = (
        db.query(Application)
        .filter(Application.job_id == job.id, Application.user_id == user.id)
        .first()
    )
    if not application:
        application = Application(job_id=job.id, user_id=user.id)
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


@router.patch("/applications/{application_id}/status")
def update_local_application(
    application_id: int, payload: dict, db: Session = Depends(get_db)
):
    require_local_mode()
    user = get_or_create_local_user(db)
    application = db.get(Application, application_id)
    if not application or application.user_id != user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    try:
        transition_application(application, str(payload.get("status", "")))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if "notes" in payload:
        application.notes = payload["notes"]
    application.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(application)
    return application


@router.get("/applications/{application_id}/documents/{kind}")
def download_local_document(
    application_id: int, kind: str, db: Session = Depends(get_db)
):
    require_local_mode()
    user = get_or_create_local_user(db)
    application = db.get(Application, application_id)
    if not application or application.user_id != user.id:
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

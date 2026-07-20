from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import CareerProfile, Job, JobMatch, User
from app.schemas import JobCreate, JobMatchResponse
from app.security import get_current_user
from app.services.ai import analyse_job

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("")
def list_jobs(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    jobs = db.query(Job).order_by(Job.discovered_at.desc()).all()
    return jobs


@router.post("")
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Job).filter(Job.url == payload.url).first()
    if existing:
        return existing
    job = Job(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.post("/{job_id}/analyse", response_model=JobMatchResponse)
def analyse(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    profile = (
        db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    )
    if not profile:
        raise HTTPException(status_code=400, detail="Career profile is missing")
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
        .filter(JobMatch.job_id == job.id, JobMatch.user_id == current_user.id)
        .first()
    )
    if match:
        for key, value in result.items():
            setattr(match, key, value)
    else:
        db.add(JobMatch(job_id=job.id, user_id=current_user.id, **result))
    db.commit()
    return result

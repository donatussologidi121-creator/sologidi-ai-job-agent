from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import CareerProfile, User
from app.security import get_current_user

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("")
def get_profile(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    profile = (
        db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    )
    return profile.profile_json if profile else {}


@router.put("")
def update_profile(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = (
        db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    )
    if profile:
        profile.profile_json = payload
    else:
        profile = CareerProfile(user_id=current_user.id, profile_json=payload)
        db.add(profile)
    db.commit()
    return payload

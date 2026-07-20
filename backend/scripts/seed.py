import json
from pathlib import Path
from app.database import Base, SessionLocal, engine
from app.models import CareerProfile, User
from app.security import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    email = "admin@sologidi.local"
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            full_name="Sologidi",
            hashed_password=hash_password("ChangeMe123!"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    profile_path = Path(__file__).resolve().parents[1] / "data" / "master_profile.json"
    data = json.loads(profile_path.read_text())
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    if profile:
        profile.profile_json = data
    else:
        db.add(CareerProfile(user_id=user.id, profile_json=data))
    db.commit()
    print("Seed complete.")
    print("Email: admin@sologidi.local")
    print("Temporary password: ChangeMe123!")
finally:
    db.close()

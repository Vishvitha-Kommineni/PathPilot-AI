from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Profile
from ..schemas import ProfileIn
from ..security import current_user
from ..services.eligibility import profile_completion, career_score

router = APIRouter(prefix="/api/profile", tags=["profile"])

def serialize(p):
    return {k: getattr(p, k) for k in ["country","state","district","education_level","degree","specialization","university","graduation_year","score","skills","certifications","experience_years","languages","interests","preferred_domain","preferred_location","job_preference","age"]}

@router.get("")
def get_profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    completion = profile_completion(p)
    return {"name": user.name, "email": user.email, "profile": serialize(p), "completion": completion, "career_score": career_score(p, completion)}

@router.put("")
def update_profile(data: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    for k, v in data.model_dump().items():
        setattr(p, k, v)
    db.commit(); db.refresh(p)
    completion = profile_completion(p)
    return {"profile": serialize(p), "completion": completion, "career_score": career_score(p, completion)}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..database import get_db, settings
from ..models import User, Profile, RoadmapTask
from ..schemas import RegisterIn, LoginIn
from ..security import hash_password, verify_password, create_token, current_user

router = APIRouter(prefix="/api/auth", tags=["authentication"])

@router.post("/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists.")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password),
                is_admin=bool(settings.ADMIN_EMAIL and email == settings.ADMIN_EMAIL.lower()))
    db.add(user); db.flush()
    db.add(Profile(user_id=user.id))
    tasks = [
        ("Complete your profile", "Add your education, skills and career preferences."),
        ("Explore matching opportunities", "Review verified vacancies and eligibility details."),
        ("Understand your target role", "Read the official syllabus or role requirements."),
        ("Build required skills", "Plan learning based on verified role requirements."),
        ("Practice and review", "Take practice tests and review explanations."),
        ("Prepare your application", "Use the official recruiting portal when eligible.")
    ]
    for i, (title, desc) in enumerate(tasks):
        db.add(RoadmapTask(user_id=user.id, title=title, description=desc, order=i))
    db.commit()
    return {"access_token": create_token(user), "token_type": "bearer", "user": {"id": user.id, "name": user.name, "email": user.email, "is_admin": user.is_admin}}

@router.post("/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password.")
    return {"access_token": create_token(user), "token_type": "bearer", "user": {"id": user.id, "name": user.name, "email": user.email, "is_admin": user.is_admin}}

@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "is_admin": user.is_admin}

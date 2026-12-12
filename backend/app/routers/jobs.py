from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import date
from ..database import get_db
from ..models import User, Job, Profile, SavedJob
from ..security import current_user
from ..services.eligibility import match_job

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

def _deadline_is_current(value):
    try:
        return date.fromisoformat(value[:10]) >= date.today()
    except (TypeError, ValueError):
        return True

def serialize(j):
    return {k:getattr(j,k) for k in ["id","title","organization","domain","location","description","qualification","age_min","age_max","experience_years","required_skills","salary","application_start","application_deadline","official_url","notification_url","source_name","verified_at","status"]}

@router.get("")
def list_jobs(user: User = Depends(current_user), db: Session = Depends(get_db), q: str = "", domain: str = ""):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    jobs = db.scalars(select(Job).where(Job.status == "active")).all()
    # A dated vacancy is hidden after its application deadline. Undated listings
    # remain visible but are clearly marked as having no stated deadline.
    jobs = [j for j in jobs if not j.application_deadline or _deadline_is_current(j.application_deadline)]
    out = []
    for j in jobs:
        if q and q.lower() not in (j.title + " " + j.organization + " " + j.description).lower(): continue
        if domain and domain.lower() not in j.domain.lower(): continue
        result = match_job(p, j)
        if result["status"] != "ineligible":
            out.append({**serialize(j), **result})
    return {"jobs": out, "count": len(out), "notice": "Only individual vacancy records with source and verification details are listed here. Official career portals are provided separately at /api/jobs/sources; portal cards are not claims of open vacancies."}

@router.get("/saved")
def saved(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(SavedJob).filter_by(user_id=user.id).all()
    return {"jobs":[serialize(db.get(Job, r.job_id)) for r in rows if db.get(Job, r.job_id)]}

@router.post("/{job_id}/save")
def save_job(job_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.get(Job, job_id): raise HTTPException(404, "Job not found.")
    exists = db.query(SavedJob).filter_by(user_id=user.id, job_id=job_id).first()
    if not exists: db.add(SavedJob(user_id=user.id, job_id=job_id)); db.commit()
    return {"saved": True}

@router.delete("/{job_id}/save")
def unsave_job(job_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.query(SavedJob).filter_by(user_id=user.id, job_id=job_id).first()
    if row: db.delete(row); db.commit()
    return {"saved": False}

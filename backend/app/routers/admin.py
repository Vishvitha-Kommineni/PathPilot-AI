from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Job, User
from ..schemas import JobIn, JobBatchIn
from ..security import admin_user

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.post("/jobs")
def add_job(data: JobIn, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    job = Job(**data.model_dump())
    db.add(job); db.commit(); db.refresh(job)
    return {"job_id": job.id, "status": "created", "message": "Listing saved. Ensure source details and verification timestamp are accurate."}


@router.post("/jobs/bulk")
def add_jobs_bulk(data: JobBatchIn, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    """Import individually verified vacancies supplied by an administrator.

    This endpoint does not scrape portals or invent vacancy data. Each row must
    include the official application URL, source name and verification date.
    """
    created = []
    for item in data.jobs:
        row = item.model_dump()
        if not row["official_url"].startswith("https://"):
            raise HTTPException(422, "Every official application URL must use HTTPS.")
        if not row["source_name"].strip() or not row["verified_at"].strip():
            raise HTTPException(422, "Every vacancy must include source_name and verified_at.")
        created.append(Job(**row))
    db.add_all(created)
    db.commit()
    return {"created": len(created), "job_ids": [j.id for j in created], "status": "created",
            "message": "Verified vacancy records imported. Confirm every detail against its official notification."}

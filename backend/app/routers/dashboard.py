from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..database import get_db
from ..models import User, Profile, Job, CareerSource, RoadmapTask, TestAttempt, SavedJob
from ..security import current_user
from datetime import date
from ..services.eligibility import profile_completion, career_score, match_job

router=APIRouter(prefix="/api/dashboard",tags=["dashboard"])

@router.get("")
def dashboard(user: User=Depends(current_user),db:Session=Depends(get_db)):
    p=db.query(Profile).filter_by(user_id=user.id).first()
    completion=profile_completion(p)
    jobs=db.scalars(select(Job).where(Job.status=="active")).all()
    def current(j):
        if not j.application_deadline:
            return True
        try:
            return date.fromisoformat(j.application_deadline[:10]) >= date.today()
        except (TypeError, ValueError):
            return True
    jobs=[j for j in jobs if current(j)]
    matched=[]
    for j in jobs:
        result=match_job(p,j)
        if result["status"] != "ineligible":
            matched.append({"id":j.id,"title":j.title,"organization":j.organization,"domain":j.domain,"location":j.location,"salary":j.salary,"application_deadline":j.application_deadline,"official_url":j.official_url,"notification_url":j.notification_url,"source_name":j.source_name,"verified_at":j.verified_at,"status":result["status"],"reasons":result["reasons"]})
    matched.sort(key=lambda x: (x["status"] == "eligible", x["verified_at"]), reverse=True)
    eligible=sum(1 for j in matched if j["status"]=="eligible")
    partial=sum(1 for j in matched if j["status"]=="partial")
    tasks=db.query(RoadmapTask).filter_by(user_id=user.id).all()
    attempts=db.query(TestAttempt).filter_by(user_id=user.id).order_by(TestAttempt.created_at.desc()).limit(5).all()
    saved=db.query(SavedJob).filter_by(user_id=user.id).count()
    return {"name":user.name,"eligible_jobs":eligible,"partial_matches":partial,"verified_active_records":len(jobs),"profile_completion":completion,"career_score":career_score(p,completion),"roadmap_total":len(tasks),"roadmap_completed":sum(t.completed for t in tasks),"recent_tests":[{"category":a.category,"score":a.score,"total":a.total,"percentage":a.percentage} for a in attempts],"saved_jobs":saved,"official_portal_sources":db.query(CareerSource).filter_by(active=True).count(),"recommended_jobs":matched[:3],"data_note":"Vacancy counts reflect individual verified listings. Official career portals are provided separately and are not counted as open vacancies."}

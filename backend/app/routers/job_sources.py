from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..database import get_db
from ..models import User, Profile, CareerSource
from ..security import current_user

router = APIRouter(prefix="/api/jobs", tags=["job sources"])


def score_source(profile, source):
    skills = {str(x).strip().lower() for x in (profile.skills or [])}
    interests = {str(x).strip().lower() for x in (profile.interests or [])}
    tags = {str(x).strip().lower() for x in (source.tags or [])}
    degree_text = " ".join([profile.degree or "", profile.specialization or "", profile.education_level or ""]).lower()
    domain = (profile.preferred_domain or "").lower()
    combined = skills | interests
    hits = sorted(tag for tag in tags if any(tag in value or value in tag for value in combined if value))
    degree_hit = any(term in degree_text for term in tags if len(term) > 3)
    domain_hit = any(term in domain or domain in term for term in tags if domain and len(term) > 2)
    score = min(100, len(hits) * 12 + (20 if degree_hit else 0) + (20 if domain_hit else 0) + (10 if profile.preferred_location and profile.preferred_location.lower() in source.location.lower() else 0))
    reasons = []
    if hits: reasons.append("Related profile skills/interests: " + ", ".join(hits[:5]))
    if degree_hit: reasons.append("Your education details may be relevant; check the individual notice.")
    if domain_hit: reasons.append("Matches your preferred domain.")
    if not reasons: reasons.append("General official source. Browse its current listings and check each role's requirements.")
    return score, reasons


@router.get("/sources")
def list_career_sources(user: User = Depends(current_user), db: Session = Depends(get_db), q: str = "", sector: str = ""):
    profile = db.query(Profile).filter_by(user_id=user.id).first()
    rows = db.scalars(select(CareerSource).where(CareerSource.active.is_(True))).all()
    preference = (profile.job_preference or "Any").strip().lower()
    out = []
    for source in rows:
        if preference in {"government", "private"} and source.sector.lower() != preference:
            continue
        if sector and source.sector.lower() != sector.lower():
            continue
        haystack = " ".join([source.name, source.category, source.description, source.sector, source.location, " ".join(source.tags or [])]).lower()
        if q and q.lower() not in haystack:
            continue
        score, reasons = score_source(profile, source)
        out.append({
            "id": source.id, "name": source.name, "sector": source.sector,
            "category": source.category, "location": source.location,
            "description": source.description, "official_url": source.official_url,
            "source_name": source.source_name, "verified_at": source.verified_at,
            "match_score": score, "match_reasons": reasons,
            "record_type": "official_portal",
        })
    out.sort(key=lambda x: (x["match_score"], x["sector"] == "Private"), reverse=True)
    return {
        "sources": out, "count": len(out),
        "notice": "These are official recruitment/career portals, not individual confirmed vacancies. Open the portal and check its current notices, eligibility and deadline before applying.",
        "profile_preference": profile.job_preference or "Any",
    }

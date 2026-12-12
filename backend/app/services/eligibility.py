def profile_completion(profile):
    fields = ["country", "education_level", "degree", "skills", "preferred_domain", "preferred_location"]
    done = 0
    for field in fields:
        value = getattr(profile, field, None)
        if value:
            done += 1
    return round(done / len(fields) * 100)

def match_job(profile, job):
    reasons = []
    blockers = []
    if job.age_min is not None or job.age_max is not None:
        if profile.age is None:
            reasons.append("Age not provided; age eligibility cannot be confirmed.")
        elif job.age_min is not None and profile.age < job.age_min:
            blockers.append(f"Below minimum age ({job.age_min}).")
        elif job.age_max is not None and profile.age > job.age_max:
            blockers.append(f"Above maximum age ({job.age_max}).")
    if job.experience_years is not None and profile.experience_years < job.experience_years:
        blockers.append(f"Requires at least {job.experience_years} years of experience.")
    req = {s.strip().lower() for s in (job.required_skills or [])}
    have = {s.strip().lower() for s in (profile.skills or [])}
    missing = sorted(req - have)
    if missing:
        reasons.append("Skills not confirmed: " + ", ".join(missing))
    if job.domain and profile.preferred_domain and job.domain.lower() != profile.preferred_domain.lower():
        reasons.append("Different preferred domain.")
    if blockers:
        status = "ineligible"
    elif reasons:
        status = "partial"
    else:
        status = "eligible"
    return {"status": status, "reasons": reasons + blockers}

def career_score(profile, completion):
    # Transparent readiness indicator; not a hiring probability.
    skill_points = min(len(profile.skills or []) * 4, 24)
    cert_points = min(len(profile.certifications or []) * 4, 12)
    experience_points = min(float(profile.experience_years or 0) * 3, 15)
    profile_points = completion * 0.49
    return min(100, round(profile_points + skill_points + cert_points + experience_points))

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db, settings
from ..models import User, Profile
from ..schemas import ChatIn
from ..security import current_user

router = APIRouter(prefix="/api/assistant", tags=["AI career assistant"])

@router.post("/chat")
def chat(data: ChatIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    context = f"Education: {p.education_level} {p.degree}; specialization: {p.specialization}; skills: {', '.join(p.skills or [])}; preferred domain: {p.preferred_domain}; location: {p.preferred_location}."
    if settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role":"system","content":"You are PathPilot AI, a careful career guidance assistant. Personalize using the profile context. Never invent active vacancies, deadlines, salaries, official eligibility rules, or URLs. Ask users to verify details in official notifications. Distinguish general guidance from verified facts. Be age-appropriate and do not request unnecessary sensitive information. Profile: "+context},
                    {"role":"user","content":data.message}
                ],
                temperature=0.3
            )
            return {"reply":response.choices[0].message.content,"mode":"llm"}
        except Exception as e:
            return {"reply":"The AI service could not be reached right now. Check your API key, model access and network connection. You can still use the built-in guidance. Error: "+str(e)[:180],"mode":"fallback"}
    msg = data.message.lower()
    if any(w in msg for w in ["eligible","job","vacanc"]):
        reply = "I can help you assess fit using your saved profile ("+context+"). The current database contains only administrator-verified listings; it is empty until verified vacancies are added. For a reliable decision, compare every mandatory condition in the official notification. Add your education, age if relevant, skills and target domain in My Profile first."
    elif "roadmap" in msg or "plan" in msg:
        reply = "Start with your target role, read its official eligibility and syllabus, identify skill gaps, schedule weekly learning, practise with clearly labelled practice tests, and track application dates from the recruiting organization's official portal. Your saved profile: "+context
    elif "study" in msg or "prepare" in msg or "syllabus" in msg:
        reply = "Choose the exact examination or role first, then use its official syllabus and notification as the source of truth. Break the syllabus into weekly topics, practise questions, and review mistakes. Your profile context: "+context
    else:
        reply = "I’m running in limited built-in guidance mode because OPENAI_API_KEY is not configured. I can provide general career-planning help, but advanced AI responses require an API key. Your profile context: "+context+" Tell me your target role or exam and I can suggest a practical next step."
    return {"reply":reply,"mode":"built-in"}

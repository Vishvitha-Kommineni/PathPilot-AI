from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, TestAttempt
from ..schemas import AnswerIn
from ..security import current_user

router = APIRouter(prefix="/api/tests", tags=["mock tests"])

BANK = {
 "General Awareness": [
  {"q":"Which institution publishes India's Union Budget?","options":["NITI Aayog","Ministry of Finance","Election Commission","RBI"],"answer":1,"why":"The Union Budget is presented by the Ministry of Finance."},
  {"q":"What does the Constitution of India describe India as in its Preamble?","options":["A monarchy","A sovereign socialist secular democratic republic","A federation of kingdoms","A military state"],"answer":1,"why":"These are the constitutional descriptors in the Preamble."},
  {"q":"Which body conducts elections to the Lok Sabha?","options":["UPSC","Election Commission of India","Supreme Court","Finance Commission"],"answer":1,"why":"The Election Commission of India supervises and conducts parliamentary elections."}
 ],
 "Quantitative Aptitude": [
  {"q":"A value increases from 80 to 100. What is the percentage increase?","options":["20%","25%","30%","25%"],"answer":1,"why":"Increase is 20; 20/80 × 100 = 25%."},
  {"q":"What is 15% of 240?","options":["24","30","36","42"],"answer":2,"why":"0.15 × 240 = 36."},
  {"q":"A train covers 150 km in 3 hours. What is its average speed?","options":["40 km/h","45 km/h","50 km/h","60 km/h"],"answer":2,"why":"Speed = distance/time = 150/3 = 50 km/h."}
 ],
 "Logical Reasoning": [
  {"q":"Find the next number: 2, 4, 8, 16, ...","options":["18","24","30","32"],"answer":3,"why":"Each term is multiplied by 2."},
  {"q":"If all roses are flowers and some flowers fade quickly, what must be true?","options":["All roses fade quickly","Some roses fade quickly","All roses are flowers","No flowers are roses"],"answer":2,"why":"Only the first statement is guaranteed."},
  {"q":"Which item does not belong?","options":["Square","Triangle","Circle","Cube"],"answer":3,"why":"Cube is three-dimensional; the others are plane shapes."}
 ],
 "English": [
  {"q":"Choose the correctly spelled word.","options":["Accomodate","Acommodate","Accommodate","Acomodate"],"answer":2,"why":"The correct spelling is accommodate."},
  {"q":"Choose the synonym of 'concise'.","options":["Brief","Unclear","Lengthy","Indirect"],"answer":0,"why":"Concise means brief and to the point."},
  {"q":"Choose the correct sentence.","options":["She have completed it.","She has completed it.","She having completed it.","She complete it yesterday."],"answer":1,"why":"Singular third-person subject uses 'has'."}
 ]
}

@router.get("")
def catalog(user: User = Depends(current_user)):
    return {"tests":[{"category":k,"questions":len(v),"duration_minutes":10,"label":"Platform-created practice questions"} for k,v in BANK.items()]}

@router.get("/{category}")
def get_test(category: str, user: User = Depends(current_user)):
    if category not in BANK: raise HTTPException(404,"Test category not found.")
    return {"category":category,"duration_minutes":10,"label":"Platform-created practice questions","questions":[{"id":str(i),"question":q["q"],"options":q["options"]} for i,q in enumerate(BANK[category])]}

@router.post("/{category}/submit")
def submit(category: str, data: AnswerIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if category not in BANK: raise HTTPException(404,"Test category not found.")
    qs = BANK[category]; score = 0; review=[]
    for i,q in enumerate(qs):
        chosen = data.answers.get(str(i))
        correct = chosen == q["answer"]
        score += int(correct)
        review.append({"question":q["q"],"selected":chosen,"correct_answer":q["answer"],"is_correct":correct,"explanation":q["why"]})
    total=len(qs); pct=round(score/total*100,1)
    db.add(TestAttempt(user_id=user.id,category=category,score=score,total=total,percentage=pct,answers=data.answers)); db.commit()
    return {"score":score,"total":total,"percentage":pct,"review":review,"label":"Platform-created practice questions"}

@router.get("/history/list")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows=db.query(TestAttempt).filter_by(user_id=user.id).order_by(TestAttempt.created_at.desc()).limit(30).all()
    return {"attempts":[{"id":r.id,"category":r.category,"score":r.score,"total":r.total,"percentage":r.percentage,"created_at":r.created_at.isoformat()} for r in rows]}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, RoadmapTask
from ..security import current_user

router = APIRouter(prefix="/api/roadmap", tags=["roadmap"])

@router.get("")
def get_roadmap(user: User = Depends(current_user), db: Session = Depends(get_db)):
    tasks = db.query(RoadmapTask).filter_by(user_id=user.id).order_by(RoadmapTask.order).all()
    return {"tasks":[{"id":t.id,"title":t.title,"description":t.description,"completed":t.completed} for t in tasks]}

@router.patch("/{task_id}")
def toggle(task_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = db.query(RoadmapTask).filter_by(id=task_id,user_id=user.id).first()
    if not task: raise HTTPException(404,"Task not found.")
    task.completed = not task.completed; db.commit()
    return {"id":task.id,"completed":task.completed}

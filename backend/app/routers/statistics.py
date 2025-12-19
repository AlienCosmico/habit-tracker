from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.habit import Habit
from app.schemas.statistics import HabitStatistics, UserOverview
from app.services.auth import get_current_user
from app.services import statistics

router = APIRouter(prefix="/statistics", tags=["Statistics"])

@router.get("/habit/{habit_id}", response_model=HabitStatistics)
def get_habit_stats(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verificar que el hábito pertenece al usuario
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user.id
    ).first()
    
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    stats = statistics.get_habit_statistics(db, habit_id)
    return stats

@router.get("/overview", response_model=UserOverview)
def get_user_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    overview = statistics.get_user_overview(db, current_user.id)
    return overview


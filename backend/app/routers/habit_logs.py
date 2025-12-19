from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models.user import User
from app.models.habit import Habit
from app.models.habit_log import HabitLog
from app.schemas.habit_log import HabitLog as HabitLogSchema, HabitLogCreate
from app.services.auth import get_current_user

router = APIRouter(prefix="/logs", tags=["Habit Logs"])

@router.post("/", response_model=HabitLogSchema, status_code=status.HTTP_201_CREATED)
def create_log(
    log: HabitLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verificar que el hábito pertenece al usuario
    habit = db.query(Habit).filter(Habit.id == log.habit_id, Habit.user_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")
    
    # Verificar si ya existe un log para esta fecha
    existing_log = db.query(HabitLog).filter(
        HabitLog.habit_id == log.habit_id,
        HabitLog.date == log.date
    ).first()
    if existing_log:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Log for this date already exists. . Use PUT to update.")
    
    db_habit_log = HabitLog(**log.dict())
    db.add(db_habit_log)
    db.commit()
    db.refresh(db_habit_log)
    return db_habit_log

@router.get("/habit/{habit_id}", response_model=List[HabitLogSchema])
def get_habit_logs(
    habit_id: int,
    start_date: date = None,
    end_date: date = None,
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
    
    # Query base
    query = db.query(HabitLog).filter(HabitLog.habit_id == habit_id)
    
    # Filtrar por rango de fechas si se proporciona
    if start_date:
        query = query.filter(HabitLog.date >= start_date)
    if end_date:
        query = query.filter(HabitLog.date <= end_date)
    
    logs = query.order_by(HabitLog.date.desc()).all()
    return logs

@router.put("/{log_id}", response_model=HabitLogSchema)
def update_log(
    log_id: int,
    completed: bool,
    notes: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Obtener el log y verificar permisos
    log = db.query(HabitLog).join(Habit).filter(
        HabitLog.id == log_id,
        Habit.user_id == current_user.id
    ).first()
    
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    
    log.completed = completed
    if notes is not None:
        log.notes = notes
    
    db.commit()
    db.refresh(log)
    return log

@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Obtener el log y verificar permisos
    log = db.query(HabitLog).join(Habit).filter(
        HabitLog.id == log_id,
        Habit.user_id == current_user.id
    ).first()
    
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    
    db.delete(log)
    db.commit()
    return None

@router.post("/toggle/{habit_id}", response_model=HabitLogSchema)
def toggle_today(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Toggle (crear/eliminar) el log de hoy para un hábito"""
    # Verificar que el hábito pertenece al usuario
    habit = db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == current_user.id
    ).first()
    
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    today = date.today()
    
    # Buscar si ya existe un log para hoy
    existing_log = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.date == today
    ).first()
    
    if existing_log:
        # Si existe, cambiar el estado completed
        existing_log.completed = not existing_log.completed
        db.commit()
        db.refresh(existing_log)
        return existing_log
    else:
        # Si no existe, crear uno nuevo
        new_log = HabitLog(
            habit_id=habit_id,
            date=today,
            completed=True
        )
        db.add(new_log)
        db.commit()
        db.refresh(new_log)
        return new_log
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from typing import Dict, List
from app.models.habit import Habit
from app.models.habit_log import HabitLog

def calculate_streak(db: Session, habit_id: int) -> int:
    """Calcula la racha actual de días consecutivos"""
    logs = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.completed == True
    ).order_by(HabitLog.date.desc()).all()
    
    if not logs:
        return 0
    
    streak = 0
    current_date = date.today()
    
    for log in logs:
        if log.date == current_date:
            streak += 1
            current_date -= timedelta(days=1)
        elif log.date < current_date:
            break
    
    return streak

def calculate_completion_rate(db: Session, habit_id: int, days: int = 30) -> float:
    """Calcula el porcentaje de completitud en los últimos N días"""
    start_date = date.today() - timedelta(days=days)
    
    total_days = days
    completed_days = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.date >= start_date,
        HabitLog.completed == True
    ).count()
    
    return (completed_days / total_days) * 100 if total_days > 0 else 0

def get_habit_statistics(db: Session, habit_id: int) -> Dict:
    """Obtiene todas las estadísticas de un hábito"""
    total_completions = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.completed == True
    ).count()
    
    current_streak = calculate_streak(db, habit_id)
    
    # Calcular la mejor racha
    logs = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.completed == True
    ).order_by(HabitLog.date).all()
    
    best_streak = 0
    temp_streak = 0
    prev_date = None
    
    for log in logs:
        if prev_date is None or log.date == prev_date + timedelta(days=1):
            temp_streak += 1
            best_streak = max(best_streak, temp_streak)
        else:
            temp_streak = 1
        prev_date = log.date
    
    completion_rate_7d = calculate_completion_rate(db, habit_id, 7)
    completion_rate_30d = calculate_completion_rate(db, habit_id, 30)
    
    return {
        "habit_id": habit_id,
        "total_completions": total_completions,
        "current_streak": current_streak,
        "best_streak": best_streak,
        "completion_rate_7days": round(completion_rate_7d, 2),
        "completion_rate_30days": round(completion_rate_30d, 2)
    }

def get_user_overview(db: Session, user_id: int) -> Dict:
    """Obtiene un resumen general de todos los hábitos del usuario"""
    habits = db.query(Habit).filter(Habit.user_id == user_id).all()
    
    total_habits = len(habits)
    today = date.today()
    
    completed_today = 0
    total_streak = 0
    
    for habit in habits:
        # Verificar si se completó hoy
        log_today = db.query(HabitLog).filter(
            HabitLog.habit_id == habit.id,
            HabitLog.date == today,
            HabitLog.completed == True
        ).first()
        
        if log_today:
            completed_today += 1
        
        # Sumar racha
        total_streak += calculate_streak(db, habit.id)
    
    return {
        "total_habits": total_habits,
        "completed_today": completed_today,
        "pending_today": total_habits - completed_today,
        "total_active_streaks": total_streak
    }
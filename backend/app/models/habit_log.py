from sqlalchemy import Column, Integer, ForeignKey, Date, DateTime, Boolean, String
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.database import Base

class HabitLog(Base):
    __tablename__ = "habit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    date = Column(Date, default=date.today, nullable=False)
    completed = Column(Boolean, default=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    habit = relationship("Habit", back_populates="logs")
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional

class HabitLogBase(BaseModel):
    date: date
    completed: bool = True
    notes: Optional[str] = None

class HabitLogCreate(HabitLogBase):
    habit_id: int

class HabitLog(HabitLogBase):
    id: int
    habit_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
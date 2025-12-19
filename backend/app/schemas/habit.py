from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.habit import FrequencyType

class HabitBase(BaseModel):
    name: str
    description: Optional[str] = None
    frequency: FrequencyType = FrequencyType.DAILY
    color: str = "#007AFF"
    icon: str = "⭐️"

class HabitCreate(HabitBase):
    pass

class HabitUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    frequency: Optional[FrequencyType] = None
    color: Optional[str] = None
    icon: Optional[str] = None

class Habit(HabitBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
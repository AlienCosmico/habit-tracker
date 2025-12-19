from pydantic import BaseModel

class HabitStatistics(BaseModel):
    habit_id: int
    total_completions: int
    current_streak: int
    best_streak: int
    completion_rate_7days: float
    completion_rate_30days: float


class UserOverview(BaseModel):
    completed_today: int
    total_habits: int
    pending_today: int
    total_active_streaks: int


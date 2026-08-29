from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class RoutineOut(BaseModel):
    id: int
    user_id: int
    coach_id: Optional[int] = None
    month_year: Optional[str] = None
    routine_data: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RoutineUpdate(BaseModel):
    routine_data: Optional[str] = None
    notes: Optional[str] = None

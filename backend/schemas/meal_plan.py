from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class MealPlanOut(BaseModel):
    id: int
    user_id: int
    calories: Optional[int] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fats_g: Optional[float] = None
    plan_data: Optional[str] = None
    supplements: Optional[str] = None
    month_year: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MealPlanUpdate(BaseModel):
    plan_data: Optional[str] = None
    supplements: Optional[str] = None
    notes: Optional[str] = None

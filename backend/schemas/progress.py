from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ProgressCreate(BaseModel):
    weight_kg: Optional[float] = None
    body_fat_pct: Optional[float] = None
    muscle_mass: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    notes: Optional[str] = None


class ProgressOut(BaseModel):
    id: int
    user_id: int
    weight_kg: Optional[float] = None
    body_fat_pct: Optional[float] = None
    muscle_mass: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    notes: Optional[str] = None
    recorded_at: datetime

    model_config = {"from_attributes": True}

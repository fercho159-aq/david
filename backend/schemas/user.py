from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    body_fat_pct: Optional[float] = None
    visceral_fat: Optional[int] = None
    muscle_mass: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    activity_level: Optional[str] = None
    experience: Optional[str] = None
    available_days: Optional[int] = None
    equipment: Optional[str] = None
    objectives: Optional[str] = None
    coach_id: Optional[int] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    body_fat_pct: Optional[float] = None
    visceral_fat: Optional[int] = None
    muscle_mass: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    activity_level: Optional[str] = None
    experience: Optional[str] = None
    available_days: Optional[int] = None
    equipment: Optional[str] = None
    objectives: Optional[str] = None


class CoachAssignment(BaseModel):
    user_id: int
    coach_id: int

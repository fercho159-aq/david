from typing import Optional

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int
    full_name: Optional[str] = None


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None           # 'M' | 'F'
    phone: Optional[str] = None
    city: Optional[str] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    body_fat_pct: Optional[float] = None
    visceral_fat: Optional[int] = None
    muscle_mass: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    activity_level: Optional[str] = None  # sedentary | light | moderate | active | very_active
    experience: Optional[str] = None      # beginner | intermediate | advanced
    available_days: Optional[int] = None  # 3 | 4 | 5 | 6
    equipment: Optional[str] = None       # full_gym | basic_gym | home
    objectives: Optional[str] = None      # comma-separated
    role: Optional[str] = "client"

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class AppointmentCreate(BaseModel):
    coach_id: int
    appointment_date: date
    time_slot: str   # e.g. '10:00'
    notes: Optional[str] = None


class AppointmentOut(BaseModel):
    id: int
    user_id: int
    coach_id: int
    appointment_date: date
    time_slot: str
    status: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AppointmentUpdate(BaseModel):
    status: Optional[str] = None   # pending | confirmed | done | cancelled
    notes: Optional[str] = None

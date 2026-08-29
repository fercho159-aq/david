"""
Router de coaches: listado, perfil y disponibilidad.
"""
from datetime import date, timedelta
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_coach, get_current_user
from backend.database import get_db
from backend.models.appointment import Appointment
from backend.models.coach import Coach
from backend.models.user import User

router = APIRouter(prefix="/coaches", tags=["Coaches"])


class CoachOut(BaseModel):
    id: int
    user_id: int
    photo_url: str | None = None
    specialties: str | None = None
    experience_years: int | None = None
    certifications: str | None = None
    description: str | None = None
    is_available: bool
    full_name: str | None = None
    email: str | None = None

    model_config = {"from_attributes": True}


def _build_coach_out(coach: Coach, db: Session) -> dict:
    user = db.query(User).filter(User.id == coach.user_id).first()
    return {
        "id": coach.id,
        "user_id": coach.user_id,
        "photo_url": coach.photo_url,
        "specialties": coach.specialties,
        "experience_years": coach.experience_years,
        "certifications": coach.certifications,
        "description": coach.description,
        "is_available": coach.is_available,
        "full_name": user.full_name if user else None,
        "email": user.email if user else None,
    }


@router.get("/", response_model=List[CoachOut])
def list_coaches(db: Session = Depends(get_db)):
    """Lista todos los coaches disponibles (público)."""
    coaches = db.query(Coach).all()
    return [_build_coach_out(c, db) for c in coaches]


@router.get("/me/clients")
def get_my_clients(
    current_user: User = Depends(get_current_coach),
    db: Session = Depends(get_db),
):
    """El coach ve la lista de sus clientes asignados."""
    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil de coach no encontrado.")

    clients = db.query(User).filter(User.coach_id == coach.id, User.is_active == True).all()
    return [
        {
            "id": c.id,
            "full_name": c.full_name,
            "email": c.email,
            "age": c.age,
            "sex": c.sex,
            "weight_kg": c.weight_kg,
            "objectives": c.objectives,
            "experience": c.experience,
        }
        for c in clients
    ]


@router.get("/{coach_id}", response_model=CoachOut)
def get_coach_profile(coach_id: int, db: Session = Depends(get_db)):
    """Obtiene el perfil público de un coach (público)."""
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coach no encontrado.")
    return _build_coach_out(coach, db)


@router.get("/{coach_id}/availability")
def get_coach_availability(
    coach_id: int,
    db: Session = Depends(get_db),
):
    """
    Obtiene los horarios disponibles del coach para los próximos 7 días.
    Excluye los slots ya reservados con status 'confirmed' o 'pending'.
    """
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coach no encontrado.")

    all_slots = ["08:00", "09:00", "10:00", "11:00", "12:00", "15:00", "16:00", "17:00", "18:00", "19:00"]
    today = date.today()
    availability: Dict[str, Any] = {}

    for i in range(1, 8):
        check_date = today + timedelta(days=i)
        date_str = check_date.isoformat()

        booked = db.query(Appointment).filter(
            Appointment.coach_id == coach_id,
            Appointment.appointment_date == check_date,
            Appointment.status.in_(["pending", "confirmed"]),
        ).all()
        booked_slots = {a.time_slot for a in booked}

        available_slots = [s for s in all_slots if s not in booked_slots]
        availability[date_str] = {
            "date": date_str,
            "weekday": check_date.strftime("%A"),
            "available_slots": available_slots,
            "booked_count": len(booked_slots),
        }

    return {"coach_id": coach_id, "availability": availability}

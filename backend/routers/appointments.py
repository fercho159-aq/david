"""
Router de citas: reservar, ver y gestionar citas con coaches.
"""
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_admin, get_current_user
from backend.database import get_db
from backend.models.appointment import Appointment
from backend.models.coach import Coach
from backend.models.user import User
from backend.schemas.appointment import AppointmentCreate, AppointmentOut, AppointmentUpdate

router = APIRouter(prefix="/appointments", tags=["Citas"])

VALID_STATUSES = ("pending", "confirmed", "done", "cancelled")


@router.post("/", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(
    payload: AppointmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """El cliente reserva una cita con un coach."""
    # Verificar que el coach existe
    coach = db.query(Coach).filter(Coach.id == payload.coach_id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coach no encontrado.")

    # Verificar disponibilidad del horario
    existing = db.query(Appointment).filter(
        Appointment.coach_id == payload.coach_id,
        Appointment.appointment_date == payload.appointment_date,
        Appointment.time_slot == payload.time_slot,
        Appointment.status.in_(["pending", "confirmed"]),
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El horario {payload.time_slot} del {payload.appointment_date} ya está reservado.",
        )

    appointment = Appointment(
        user_id=current_user.id,
        coach_id=payload.coach_id,
        appointment_date=payload.appointment_date,
        time_slot=payload.time_slot,
        status="pending",
        notes=payload.notes,
        created_at=datetime.utcnow(),
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@router.get("/me", response_model=List[AppointmentOut])
def get_my_appointments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """El cliente ve sus propias citas."""
    return (
        db.query(Appointment)
        .filter(Appointment.user_id == current_user.id)
        .order_by(Appointment.appointment_date.desc())
        .all()
    )


@router.get("/coach/me", response_model=List[AppointmentOut])
def get_coach_appointments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """El coach ve las citas asignadas a él."""
    if current_user.role not in ("coach", "admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")

    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil de coach no encontrado.")

    return (
        db.query(Appointment)
        .filter(Appointment.coach_id == coach.id)
        .order_by(Appointment.appointment_date.asc())
        .all()
    )


@router.get("/", response_model=List[AppointmentOut])
def get_all_appointments(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Admin ve todas las citas del sistema."""
    return db.query(Appointment).order_by(Appointment.appointment_date.desc()).all()


@router.put("/{appointment_id}", response_model=AppointmentOut)
def update_appointment(
    appointment_id: int,
    payload: AppointmentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actualiza el estado de una cita (coach o admin)."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada.")

    if current_user.role == "admin":
        pass
    elif current_user.role == "coach":
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        if not coach or appointment.coach_id != coach.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permisos sobre esta cita.")
    elif current_user.role == "client":
        # Clients can only cancel their own appointments
        if appointment.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")
        if payload.status and payload.status != "cancelled":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Los clientes solo pueden cancelar sus propias citas.",
            )
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")

    if payload.status:
        if payload.status not in VALID_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Los estados válidos son: {', '.join(VALID_STATUSES)}",
            )
        appointment.status = payload.status

    if payload.notes is not None:
        appointment.notes = payload.notes

    db.commit()
    db.refresh(appointment)
    return appointment


@router.delete("/{appointment_id}", status_code=status.HTTP_200_OK)
def cancel_appointment(
    appointment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancela una cita. El cliente puede cancelar las suyas; admin y coach pueden cancelar cualquiera."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada.")

    if current_user.role == "client" and appointment.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No puedes cancelar citas de otros usuarios.")

    appointment.status = "cancelled"
    db.commit()
    return {"message": "Cita cancelada exitosamente.", "appointment_id": appointment_id}

"""
Router de administración: estadísticas, gestión de usuarios y coaches.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_admin
from backend.database import get_db
from backend.models.appointment import Appointment
from backend.models.coach import Coach
from backend.models.evaluation import Evaluation
from backend.models.progress import ProgressRecord
from backend.models.user import User
from backend.schemas.user import CoachAssignment, UserOut

router = APIRouter(prefix="/admin", tags=["Administración"])


@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Retorna estadísticas generales del dashboard de administración."""
    total_users = db.query(User).filter(User.role == "client").count()
    active_users = db.query(User).filter(User.role == "client", User.is_active == True).count()
    inactive_users = total_users - active_users
    total_coaches = db.query(Coach).count()
    total_evaluations = db.query(Evaluation).count()
    total_appointments = db.query(Appointment).count()
    pending_appointments = db.query(Appointment).filter(Appointment.status == "pending").count()
    confirmed_appointments = db.query(Appointment).filter(Appointment.status == "confirmed").count()
    done_appointments = db.query(Appointment).filter(Appointment.status == "done").count()
    total_progress_records = db.query(ProgressRecord).count()

    # Users without coach
    users_without_coach = db.query(User).filter(
        User.role == "client", User.coach_id == None, User.is_active == True
    ).count()

    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "inactive": inactive_users,
            "without_coach": users_without_coach,
        },
        "coaches": {
            "total": total_coaches,
        },
        "evaluations": {
            "total": total_evaluations,
        },
        "appointments": {
            "total": total_appointments,
            "pending": pending_appointments,
            "confirmed": confirmed_appointments,
            "done": done_appointments,
        },
        "progress_records": {
            "total": total_progress_records,
        },
    }


@router.put("/assign-coach")
def assign_coach(
    payload: CoachAssignment,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Asigna un coach a un cliente."""
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado.")

    coach = db.query(Coach).filter(Coach.id == payload.coach_id).first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coach no encontrado.")

    user.coach_id = payload.coach_id
    db.commit()
    db.refresh(user)

    coach_user = db.query(User).filter(User.id == coach.user_id).first()
    return {
        "message": f"Coach asignado exitosamente.",
        "user_id": user.id,
        "user_name": user.full_name,
        "coach_id": coach.id,
        "coach_name": coach_user.full_name if coach_user else None,
    }


@router.get("/users")
def list_all_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Lista todos los usuarios con información de coach asignado."""
    users = db.query(User).all()
    result = []
    for u in users:
        coach_name = None
        if u.coach_id:
            coach = db.query(Coach).filter(Coach.id == u.coach_id).first()
            if coach:
                coach_user = db.query(User).filter(User.id == coach.user_id).first()
                coach_name = coach_user.full_name if coach_user else None
        result.append({
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "coach_id": u.coach_id,
            "coach_name": coach_name,
            "age": u.age,
            "sex": u.sex,
            "weight_kg": u.weight_kg,
            "objectives": u.objectives,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        })
    return result


@router.get("/coaches")
def list_all_coaches(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Lista todos los coaches con conteo de clientes."""
    coaches = db.query(Coach).all()
    result = []
    for c in coaches:
        coach_user = db.query(User).filter(User.id == c.user_id).first()
        client_count = db.query(User).filter(User.coach_id == c.id).count()
        result.append({
            "id": c.id,
            "user_id": c.user_id,
            "full_name": coach_user.full_name if coach_user else None,
            "email": coach_user.email if coach_user else None,
            "specialties": c.specialties,
            "experience_years": c.experience_years,
            "certifications": c.certifications,
            "is_available": c.is_available,
            "client_count": client_count,
        })
    return result


@router.get("/appointments")
def list_all_appointments(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Lista todas las citas del sistema con información del cliente y coach."""
    appointments = db.query(Appointment).order_by(Appointment.appointment_date.desc()).all()
    result = []
    for a in appointments:
        client = db.query(User).filter(User.id == a.user_id).first()
        coach_profile = db.query(Coach).filter(Coach.id == a.coach_id).first()
        coach_user = db.query(User).filter(User.id == coach_profile.user_id).first() if coach_profile else None
        result.append({
            "id": a.id,
            "user_id": a.user_id,
            "client_name": client.full_name if client else None,
            "client_email": client.email if client else None,
            "coach_id": a.coach_id,
            "coach_name": coach_user.full_name if coach_user else None,
            "appointment_date": a.appointment_date.isoformat() if a.appointment_date else None,
            "time_slot": a.time_slot,
            "status": a.status,
            "notes": a.notes,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        })
    return result


@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Activa o desactiva un usuario."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado.")

    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede desactivar a un administrador.",
        )

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)

    action = "activado" if user.is_active else "desactivado"
    return {
        "message": f"Usuario {action} exitosamente.",
        "user_id": user.id,
        "is_active": user.is_active,
    }

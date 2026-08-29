"""
Router de progreso: registrar y consultar el progreso físico del cliente.
"""
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.coach import Coach
from backend.models.progress import ProgressRecord
from backend.models.user import User
from backend.schemas.progress import ProgressCreate, ProgressOut

router = APIRouter(prefix="/progress", tags=["Progreso"])


@router.post("/", response_model=ProgressOut, status_code=status.HTTP_201_CREATED)
def create_progress_record(
    payload: ProgressCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Registra un nuevo control de progreso para el usuario autenticado."""
    record = ProgressRecord(
        user_id=current_user.id,
        weight_kg=payload.weight_kg,
        body_fat_pct=payload.body_fat_pct,
        muscle_mass=payload.muscle_mass,
        waist_cm=payload.waist_cm,
        hip_cm=payload.hip_cm,
        notes=payload.notes,
        recorded_at=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/me", response_model=List[ProgressOut])
def get_my_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el historial de progreso del usuario autenticado."""
    return (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == current_user.id)
        .order_by(ProgressRecord.recorded_at.desc())
        .all()
    )


@router.get("/user/{user_id}", response_model=List[ProgressOut])
def get_user_progress(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el progreso de un usuario. Solo coach asignado o admin."""
    if current_user.role == "admin":
        pass
    elif current_user.role == "coach":
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        target = db.query(User).filter(User.id == user_id).first()
        if not coach or not target or target.coach_id != coach.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes acceso al progreso de este usuario.")
    elif current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Solo puedes ver tu propio progreso.")

    return (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == user_id)
        .order_by(ProgressRecord.recorded_at.desc())
        .all()
    )

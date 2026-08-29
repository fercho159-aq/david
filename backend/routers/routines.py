"""
Router de rutinas de entrenamiento.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.coach import Coach
from backend.models.routine import Routine
from backend.models.user import User
from backend.schemas.routine import RoutineOut, RoutineUpdate

router = APIRouter(prefix="/routines", tags=["Rutinas"])


@router.get("/me", response_model=RoutineOut)
def get_my_routine(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene la rutina más reciente del usuario autenticado."""
    routine = (
        db.query(Routine)
        .filter(Routine.user_id == current_user.id)
        .order_by(Routine.created_at.desc())
        .first()
    )
    if not routine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tienes rutinas generadas. Completa tu perfil para obtener tu rutina personalizada.",
        )
    return routine


@router.get("/user/{user_id}", response_model=List[RoutineOut])
def get_user_routines(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene las rutinas de un usuario. Solo coach asignado o admin."""
    if current_user.role == "admin":
        pass
    elif current_user.role == "coach":
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        target = db.query(User).filter(User.id == user_id).first()
        if not coach or not target or target.coach_id != coach.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")
    elif current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")

    return db.query(Routine).filter(Routine.user_id == user_id).order_by(Routine.created_at.desc()).all()


@router.put("/{routine_id}", response_model=RoutineOut)
def update_routine(
    routine_id: int,
    payload: RoutineUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actualiza una rutina. Solo el coach asignado o admin puede modificar."""
    routine = db.query(Routine).filter(Routine.id == routine_id).first()
    if not routine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rutina no encontrada.")

    if current_user.role not in ("coach", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los coaches y administradores pueden modificar rutinas.",
        )

    if payload.routine_data is not None:
        routine.routine_data = payload.routine_data
    if payload.notes is not None:
        routine.notes = payload.notes

    from datetime import datetime
    routine.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(routine)
    return routine

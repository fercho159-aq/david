"""
Router de evaluaciones: diagnóstico IA del usuario.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.coach import Coach
from backend.models.evaluation import Evaluation
from backend.models.user import User
from backend.schemas.evaluation import EvaluationOut

router = APIRouter(prefix="/evaluations", tags=["Evaluaciones"])


@router.get("/me", response_model=EvaluationOut)
def get_my_latest_evaluation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene la evaluación más reciente del usuario autenticado."""
    evaluation = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == current_user.id)
        .order_by(Evaluation.created_at.desc())
        .first()
    )
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tienes evaluaciones registradas. Completa tu perfil para generar tu primera evaluación.",
        )
    return evaluation


@router.get("/me/history", response_model=List[EvaluationOut])
def get_my_evaluation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el historial completo de evaluaciones del usuario autenticado."""
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == current_user.id)
        .order_by(Evaluation.created_at.desc())
        .all()
    )
    return evaluations


@router.get("/user/{user_id}", response_model=List[EvaluationOut])
def get_user_evaluations(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Obtiene evaluaciones de un usuario específico.
    Solo accesible por el coach asignado o administradores.
    """
    if current_user.role == "admin":
        pass  # Admins can see all
    elif current_user.role == "coach":
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        target_user = db.query(User).filter(User.id == user_id).first()
        if not coach or not target_user or target_user.coach_id != coach.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para ver las evaluaciones de este usuario.",
            )
    else:
        if current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo puedes ver tus propias evaluaciones.",
            )

    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id)
        .order_by(Evaluation.created_at.desc())
        .all()
    )
    return evaluations

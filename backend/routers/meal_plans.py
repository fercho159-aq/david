"""
Router de planes alimentarios.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.coach import Coach
from backend.models.meal_plan import MealPlan
from backend.models.user import User
from backend.schemas.meal_plan import MealPlanOut, MealPlanUpdate

router = APIRouter(prefix="/meal-plans", tags=["Planes Alimentarios"])


@router.get("/me", response_model=MealPlanOut)
def get_my_meal_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el plan alimentario más reciente del usuario autenticado."""
    plan = (
        db.query(MealPlan)
        .filter(MealPlan.user_id == current_user.id)
        .order_by(MealPlan.created_at.desc())
        .first()
    )
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tienes un plan alimentario generado. Completa tu perfil para obtener tu plan.",
        )
    return plan


@router.get("/user/{user_id}", response_model=List[MealPlanOut])
def get_user_meal_plans(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene los planes de un usuario. Solo coach asignado o admin."""
    if current_user.role == "admin":
        pass
    elif current_user.role == "coach":
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        target = db.query(User).filter(User.id == user_id).first()
        if not coach or not target or target.coach_id != coach.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")
    elif current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")

    return (
        db.query(MealPlan)
        .filter(MealPlan.user_id == user_id)
        .order_by(MealPlan.created_at.desc())
        .all()
    )


@router.put("/{plan_id}", response_model=MealPlanOut)
def update_meal_plan(
    plan_id: int,
    payload: MealPlanUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actualiza un plan alimentario. Solo coach o admin."""
    plan = db.query(MealPlan).filter(MealPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan alimentario no encontrado.")

    if current_user.role not in ("coach", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los coaches y administradores pueden modificar planes alimentarios.",
        )

    if payload.plan_data is not None:
        plan.plan_data = payload.plan_data
    if payload.supplements is not None:
        plan.supplements = payload.supplements

    db.commit()
    db.refresh(plan)
    return plan

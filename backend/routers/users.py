"""
Router de usuarios: perfil, actualización y listado.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_admin, get_current_user
from backend.database import get_db
from backend.models.user import User
from backend.schemas.user import UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["Usuarios"])


@router.get("/me", response_model=UserOut)
def get_my_profile(current_user: User = Depends(get_current_user)):
    """Obtiene el perfil completo del usuario autenticado."""
    return current_user


@router.put("/me", response_model=UserOut)
def update_my_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Actualiza el perfil del usuario autenticado."""
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/", response_model=list[UserOut])
def list_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Lista todos los usuarios del sistema (solo administradores)."""
    return db.query(User).all()


@router.get("/{user_id}", response_model=UserOut)
def get_user_by_id(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Obtiene el perfil de un usuario por ID.
    - Los administradores pueden ver cualquier usuario.
    - Los coaches pueden ver a sus clientes asignados.
    - Los clientes solo pueden ver su propio perfil.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado.")

    if current_user.role == "admin":
        return user

    if current_user.role == "coach":
        # Verificar que el usuario sea cliente del coach
        from backend.models.coach import Coach
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        if coach and user.coach_id == coach.id:
            return user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes acceso a este usuario.")

    if current_user.id == user_id:
        return user

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado.")

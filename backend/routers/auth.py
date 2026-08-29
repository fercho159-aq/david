"""
Router de autenticación: registro, login y perfil actual.
"""
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.core.security import create_access_token, hash_password, verify_password
from backend.database import get_db
from backend.models.evaluation import Evaluation
from backend.models.meal_plan import MealPlan
from backend.models.routine import Routine
from backend.models.user import User
from backend.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from backend.schemas.user import UserOut
from backend.services.ai_analyzer import analyze_user
from backend.services.meal_generator import generate_meal_plan
from backend.services.routine_generator import generate_monthly_routine

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Registra un nuevo usuario, genera su análisis corporal IA,
    rutina y plan alimentario automáticamente.
    """
    # Verificar si el email ya existe
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe una cuenta con ese correo electrónico.",
        )

    # Crear usuario
    new_user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role or "client",
        full_name=payload.full_name,
        age=payload.age,
        sex=payload.sex,
        phone=payload.phone,
        city=payload.city,
        weight_kg=payload.weight_kg,
        height_cm=payload.height_cm,
        body_fat_pct=payload.body_fat_pct,
        visceral_fat=payload.visceral_fat,
        muscle_mass=payload.muscle_mass,
        waist_cm=payload.waist_cm,
        hip_cm=payload.hip_cm,
        activity_level=payload.activity_level,
        experience=payload.experience,
        available_days=payload.available_days,
        equipment=payload.equipment,
        objectives=payload.objectives,
        created_at=datetime.utcnow(),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Si es cliente con datos completos, generar análisis IA
    if new_user.role == "client" and new_user.weight_kg and new_user.height_cm:
        user_dict = {
            "full_name": new_user.full_name,
            "age": new_user.age,
            "sex": new_user.sex,
            "weight_kg": new_user.weight_kg,
            "height_cm": new_user.height_cm,
            "body_fat_pct": new_user.body_fat_pct,
            "visceral_fat": new_user.visceral_fat,
            "muscle_mass": new_user.muscle_mass,
            "waist_cm": new_user.waist_cm,
            "hip_cm": new_user.hip_cm,
            "activity_level": new_user.activity_level,
            "experience": new_user.experience,
            "available_days": new_user.available_days,
            "equipment": new_user.equipment,
            "objectives": new_user.objectives,
        }

        analysis = analyze_user(user_dict)

        # Guardar evaluación
        evaluation = Evaluation(
            user_id=new_user.id,
            bmi=analysis["bmi"],
            bmi_category=analysis["bmi_category"],
            recommended_weight=analysis["recommended_weight"],
            body_state=analysis["body_state"],
            fat_percentage=analysis["fat_percentage"],
            muscle_level=analysis["muscle_level"],
            visceral_risk=analysis["visceral_risk"],
            recommended_calories=analysis["recommended_calories"],
            protein_g=analysis["protein_g"],
            carbs_g=analysis["carbs_g"],
            fats_g=analysis["fats_g"],
            diagnosis_text=analysis["diagnosis_text"],
            recommendations=analysis["recommendations"],
            estimated_time=analysis["estimated_time"],
            created_at=datetime.utcnow(),
        )
        db.add(evaluation)

        # Generar y guardar rutina
        routine_data = generate_monthly_routine(user_dict)
        current_month = datetime.utcnow().strftime("%Y-%m")
        routine = Routine(
            user_id=new_user.id,
            month_year=current_month,
            routine_data=json.dumps(routine_data, ensure_ascii=False),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(routine)

        # Generar y guardar plan alimentario
        meal_data = generate_meal_plan(
            user_dict,
            analysis["recommended_calories"],
            analysis["protein_g"],
            analysis["carbs_g"],
            analysis["fats_g"],
        )
        meal_plan = MealPlan(
            user_id=new_user.id,
            calories=analysis["recommended_calories"],
            protein_g=analysis["protein_g"],
            carbs_g=analysis["carbs_g"],
            fats_g=analysis["fats_g"],
            plan_data=json.dumps(meal_data, ensure_ascii=False),
            supplements=json.dumps(meal_data.get("supplements", []), ensure_ascii=False),
            month_year=current_month,
            created_at=datetime.utcnow(),
        )
        db.add(meal_plan)
        db.commit()

    # Generar token
    token = create_access_token({"sub": str(new_user.id), "role": new_user.role})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=new_user.role,
        user_id=new_user.id,
        full_name=new_user.full_name,
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Autentica al usuario y retorna un JWT."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu cuenta ha sido desactivada. Contacta al administrador.",
        )

    token = create_access_token({"sub": str(user.id), "role": user.role})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name,
    )


# Also support OAuth2 form-based login for Swagger UI compatibility
@router.post("/token", response_model=TokenResponse, include_in_schema=False)
def login_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login compatible con el esquema OAuth2PasswordBearer para Swagger."""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos.",
        )
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name,
    )


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """Retorna la información del usuario autenticado."""
    return current_user

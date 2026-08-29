"""
FitPro Seed Script
Crea datos iniciales: admin, coaches y cliente demo con análisis IA.
Es idempotente: seguro de ejecutar múltiples veces.

Uso: python -m backend.seed
"""
import json
import sys
from datetime import datetime

from backend.core.security import hash_password
from backend.database import SessionLocal, create_tables
from backend.models.coach import Coach
from backend.models.evaluation import Evaluation
from backend.models.meal_plan import MealPlan
from backend.models.routine import Routine
from backend.models.user import User
from backend.services.ai_analyzer import analyze_user
from backend.services.meal_generator import generate_meal_plan
from backend.services.routine_generator import generate_monthly_routine


def run_seed():
    """Ejecuta el proceso completo de seed de datos iniciales."""
    create_tables()
    db = SessionLocal()

    try:
        print("[SEED] Iniciando proceso de seed...")

        # ------------------------------------------------------------------
        # 1. Admin
        # ------------------------------------------------------------------
        admin_email = "admin@fitpro.com"
        admin = db.query(User).filter(User.email == admin_email).first()
        if not admin:
            admin = User(
                email=admin_email,
                hashed_password=hash_password("Admin123!"),
                role="admin",
                full_name="FitPro Admin",
                is_active=True,
                created_at=datetime.utcnow(),
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print(f"[SEED] ✓ Admin creado: {admin_email}")
        else:
            print(f"[SEED] → Admin ya existe: {admin_email}")

        # ------------------------------------------------------------------
        # 2. Coach 1 — Alejandro
        # ------------------------------------------------------------------
        coach1_email = "alejandro@fitpro.com"
        coach1_user = db.query(User).filter(User.email == coach1_email).first()
        if not coach1_user:
            coach1_user = User(
                email=coach1_email,
                hashed_password=hash_password("Coach123!"),
                role="coach",
                full_name="Alejandro Fitness",
                is_active=True,
                created_at=datetime.utcnow(),
            )
            db.add(coach1_user)
            db.commit()
            db.refresh(coach1_user)
            print(f"[SEED] ✓ Usuario Coach 1 creado: {coach1_email}")

        coach1_profile = db.query(Coach).filter(Coach.user_id == coach1_user.id).first()
        if not coach1_profile:
            coach1_profile = Coach(
                user_id=coach1_user.id,
                specialties="Ganancia muscular,Recomposición corporal,Entrenamiento de fuerza",
                experience_years=8,
                certifications="NSCA-CPT, FMS Level 2",
                description=(
                    "Especialista en transformación física con 8 años de experiencia ayudando a atletas "
                    "y personas comunes a alcanzar su máximo potencial. Mi metodología se basa en la "
                    "ciencia del entrenamiento y la nutrición, combinada con un enfoque personalizado "
                    "que respeta la individualidad de cada cliente."
                ),
                is_available=True,
                created_at=datetime.utcnow(),
            )
            db.add(coach1_profile)
            db.commit()
            db.refresh(coach1_profile)
            print(f"[SEED] ✓ Perfil Coach 1 creado (ID: {coach1_profile.id})")
        else:
            print(f"[SEED] → Coach 1 ya tiene perfil (ID: {coach1_profile.id})")

        # ------------------------------------------------------------------
        # 3. Coach 2 — Mariana
        # ------------------------------------------------------------------
        coach2_email = "mariana@fitpro.com"
        coach2_user = db.query(User).filter(User.email == coach2_email).first()
        if not coach2_user:
            coach2_user = User(
                email=coach2_email,
                hashed_password=hash_password("Coach123!"),
                role="coach",
                full_name="Mariana Wellness",
                is_active=True,
                created_at=datetime.utcnow(),
            )
            db.add(coach2_user)
            db.commit()
            db.refresh(coach2_user)
            print(f"[SEED] ✓ Usuario Coach 2 creado: {coach2_email}")

        coach2_profile = db.query(Coach).filter(Coach.user_id == coach2_user.id).first()
        if not coach2_profile:
            coach2_profile = Coach(
                user_id=coach2_user.id,
                specialties="Pérdida de grasa,Entrenamiento femenino,Hábitos saludables",
                experience_years=6,
                certifications="ACE, Precision Nutrition Level 1",
                description=(
                    "Apasionada del bienestar femenino y la transformación saludable. Especialista en "
                    "crear hábitos sostenibles que duran toda la vida. Creo firmemente que el fitness "
                    "es un estilo de vida, no un destino, y mi misión es acompañarte en cada paso del "
                    "camino hacia tu mejor versión."
                ),
                is_available=True,
                created_at=datetime.utcnow(),
            )
            db.add(coach2_profile)
            db.commit()
            db.refresh(coach2_profile)
            print(f"[SEED] ✓ Perfil Coach 2 creado (ID: {coach2_profile.id})")
        else:
            print(f"[SEED] → Coach 2 ya tiene perfil (ID: {coach2_profile.id})")

        # ------------------------------------------------------------------
        # 4. Demo client — Carlos
        # ------------------------------------------------------------------
        demo_email = "demo@fitpro.com"
        demo_user = db.query(User).filter(User.email == demo_email).first()
        if not demo_user:
            demo_user = User(
                email=demo_email,
                hashed_password=hash_password("Demo123!"),
                role="client",
                full_name="Carlos Demo",
                age=28,
                sex="M",
                phone="+52 55 1234 5678",
                city="Ciudad de México",
                weight_kg=82.5,
                height_cm=178.0,
                body_fat_pct=22.0,
                visceral_fat=7,
                muscle_mass=35.0,
                waist_cm=88.0,
                hip_cm=98.0,
                activity_level="moderate",
                experience="beginner",
                available_days=4,
                equipment="full_gym",
                objectives="fat_loss,muscle_gain",
                coach_id=coach1_profile.id,
                is_active=True,
                created_at=datetime.utcnow(),
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            print(f"[SEED] ✓ Cliente demo creado: {demo_email}")
        else:
            print(f"[SEED] → Cliente demo ya existe: {demo_email}")

        # Generar análisis IA, rutina y plan para el cliente demo
        demo_evaluation = db.query(Evaluation).filter(Evaluation.user_id == demo_user.id).first()
        if not demo_evaluation:
            user_dict = {
                "full_name": demo_user.full_name,
                "age": demo_user.age,
                "sex": demo_user.sex,
                "weight_kg": demo_user.weight_kg,
                "height_cm": demo_user.height_cm,
                "body_fat_pct": demo_user.body_fat_pct,
                "visceral_fat": demo_user.visceral_fat,
                "muscle_mass": demo_user.muscle_mass,
                "waist_cm": demo_user.waist_cm,
                "hip_cm": demo_user.hip_cm,
                "activity_level": demo_user.activity_level,
                "experience": demo_user.experience,
                "available_days": demo_user.available_days,
                "equipment": demo_user.equipment,
                "objectives": demo_user.objectives,
            }

            print("[SEED] Generando análisis IA para el cliente demo...")
            analysis = analyze_user(user_dict)

            # Guardar evaluación
            evaluation = Evaluation(
                user_id=demo_user.id,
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
            print("[SEED] ✓ Evaluación del cliente demo generada.")

            # Generar y guardar rutina
            routine_data = generate_monthly_routine(user_dict)
            current_month = datetime.utcnow().strftime("%Y-%m")
            routine = Routine(
                user_id=demo_user.id,
                coach_id=coach1_profile.id,
                month_year=current_month,
                routine_data=json.dumps(routine_data, ensure_ascii=False),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(routine)
            print("[SEED] ✓ Rutina del cliente demo generada.")

            # Generar y guardar plan alimentario
            meal_data = generate_meal_plan(
                user_dict,
                analysis["recommended_calories"],
                analysis["protein_g"],
                analysis["carbs_g"],
                analysis["fats_g"],
            )
            meal_plan = MealPlan(
                user_id=demo_user.id,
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
            print("[SEED] ✓ Plan alimentario del cliente demo generado.")

            db.commit()
        else:
            print("[SEED] → El cliente demo ya tiene evaluación.")

        print("\n[SEED] ✅ Seed completado exitosamente.")
        print("[SEED] Credenciales:")
        print("[SEED]   Admin:  admin@fitpro.com / Admin123!")
        print("[SEED]   Coach1: alejandro@fitpro.com / Coach123!")
        print("[SEED]   Coach2: mariana@fitpro.com / Coach123!")
        print("[SEED]   Demo:   demo@fitpro.com / Demo123!")

    except Exception as e:
        db.rollback()
        print(f"[SEED] ❌ Error durante el seed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()

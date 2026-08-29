from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text

from backend.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # BMI analysis
    bmi = Column(Float, nullable=True)
    bmi_category = Column(String, nullable=True)
    recommended_weight = Column(Float, nullable=True)
    body_state = Column(String, nullable=True)

    # Body composition analysis
    fat_percentage = Column(Float, nullable=True)
    muscle_level = Column(String, nullable=True)
    visceral_risk = Column(String, nullable=True)

    # Nutrition targets
    recommended_calories = Column(Integer, nullable=True)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fats_g = Column(Float, nullable=True)

    # Diagnosis
    diagnosis_text = Column(Text, nullable=True)
    recommendations = Column(Text, nullable=True)
    estimated_time = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

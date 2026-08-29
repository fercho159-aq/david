from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text

from backend.database import Base


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    calories = Column(Integer, nullable=True)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fats_g = Column(Float, nullable=True)

    plan_data = Column(Text, nullable=True)    # JSON string with full plan
    supplements = Column(Text, nullable=True)  # JSON string with supplement list
    month_year = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

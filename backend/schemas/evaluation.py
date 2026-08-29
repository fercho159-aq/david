from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class EvaluationOut(BaseModel):
    id: int
    user_id: int
    bmi: Optional[float] = None
    bmi_category: Optional[str] = None
    recommended_weight: Optional[float] = None
    body_state: Optional[str] = None
    fat_percentage: Optional[float] = None
    muscle_level: Optional[str] = None
    visceral_risk: Optional[str] = None
    recommended_calories: Optional[int] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fats_g: Optional[float] = None
    diagnosis_text: Optional[str] = None
    recommendations: Optional[str] = None
    estimated_time: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}

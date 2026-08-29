from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)

from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="client", nullable=False)  # 'client' | 'coach' | 'admin'

    # Personal info
    full_name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    sex = Column(String, nullable=True)   # 'M' | 'F'
    phone = Column(String, nullable=True)
    city = Column(String, nullable=True)

    # Body composition
    weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    body_fat_pct = Column(Float, nullable=True)
    visceral_fat = Column(Integer, nullable=True)
    muscle_mass = Column(Float, nullable=True)
    waist_cm = Column(Float, nullable=True)
    hip_cm = Column(Float, nullable=True)

    # Training profile
    activity_level = Column(String, nullable=True)   # sedentary | light | moderate | active | very_active
    experience = Column(String, nullable=True)        # beginner | intermediate | advanced
    available_days = Column(Integer, nullable=True)   # 3 | 4 | 5 | 6
    equipment = Column(String, nullable=True)         # full_gym | basic_gym | home
    objectives = Column(String, nullable=True)        # comma-separated: muscle_gain,fat_loss,...

    # Relationships
    coach_id = Column(Integer, ForeignKey("coaches.id"), nullable=True)

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

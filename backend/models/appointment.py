from datetime import datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text

from backend.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    coach_id = Column(Integer, ForeignKey("coaches.id"), nullable=False, index=True)

    appointment_date = Column(Date, nullable=False)
    time_slot = Column(String, nullable=False)  # e.g. '10:00'
    status = Column(String, default="pending", nullable=False)  # pending | confirmed | done | cancelled
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

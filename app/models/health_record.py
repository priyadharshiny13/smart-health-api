from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.base import Base


class RecordType(str, enum.Enum):
    blood_test = "blood_test"
    imaging = "imaging"
    diagnosis = "diagnosis"
    prescription = "prescription"
    general = "general"


class HealthRecord(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    record_type = Column(Enum(RecordType), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    blood_pressure = Column(String(20))
    heart_rate = Column(Integer)
    temperature = Column(Float)
    glucose_level = Column(Float)
    weight = Column(Float)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    patient = relationship("User", foreign_keys=[patient_id], back_populates="health_records")

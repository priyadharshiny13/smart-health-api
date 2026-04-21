from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.health_record import RecordType


class HealthRecordCreate(BaseModel):
    record_type: RecordType
    title: str
    description: Optional[str] = None
    blood_pressure: Optional[str] = None
    heart_rate: Optional[int] = None
    temperature: Optional[float] = None
    glucose_level: Optional[float] = None
    weight: Optional[float] = None
    notes: Optional[str] = None


class HealthRecordUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    blood_pressure: Optional[str] = None
    heart_rate: Optional[int] = None
    temperature: Optional[float] = None
    glucose_level: Optional[float] = None
    weight: Optional[float] = None
    notes: Optional[str] = None


class HealthRecordResponse(BaseModel):
    id: int
    patient_id: int
    record_type: RecordType
    title: str
    description: Optional[str]
    blood_pressure: Optional[str]
    heart_rate: Optional[int]
    temperature: Optional[float]
    glucose_level: Optional[float]
    weight: Optional[float]
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}

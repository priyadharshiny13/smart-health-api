from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.health_record import HealthRecord
from app.schemas.health_record import HealthRecordCreate, HealthRecordUpdate


def create_record(db: Session, patient_id: int, payload: HealthRecordCreate) -> HealthRecord:
    record = HealthRecord(patient_id=patient_id, **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_record(db: Session, record_id: int, user_id: int, role: str) -> HealthRecord:
    record = db.query(HealthRecord).filter(HealthRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    # Patients can only view their own records
    if role == "patient" and record.patient_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return record


def list_records(db: Session, patient_id: int, skip: int = 0, limit: int = 20) -> list[HealthRecord]:
    return (
        db.query(HealthRecord)
        .filter(HealthRecord.patient_id == patient_id)
        .order_by(HealthRecord.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_record(db: Session, record_id: int, user_id: int, payload: HealthRecordUpdate) -> HealthRecord:
    record = db.query(HealthRecord).filter(HealthRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    if record.patient_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


def delete_record(db: Session, record_id: int, user_id: int) -> None:
    record = db.query(HealthRecord).filter(HealthRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    if record.patient_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    db.delete(record)
    db.commit()

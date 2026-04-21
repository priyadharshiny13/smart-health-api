from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.schemas.health_record import HealthRecordCreate, HealthRecordUpdate, HealthRecordResponse
from app.services.health_service import (
    create_record, get_record, list_records, update_record, delete_record,
)
from app.models.user import User

router = APIRouter(prefix="/health-records", tags=["Health Records"])


@router.post("/", response_model=HealthRecordResponse, status_code=201)
def create_health_record(
    payload: HealthRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new health record for the current patient."""
    return create_record(db, patient_id=current_user.id, payload=payload)


@router.get("/", response_model=list[HealthRecordResponse])
def get_my_records(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all health records for the current user."""
    return list_records(db, patient_id=current_user.id, skip=skip, limit=limit)


@router.get("/{record_id}", response_model=HealthRecordResponse)
def get_health_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single health record by ID."""
    return get_record(db, record_id, user_id=current_user.id, role=current_user.role)


@router.put("/{record_id}", response_model=HealthRecordResponse)
def update_health_record(
    record_id: int,
    payload: HealthRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a health record."""
    return update_record(db, record_id, user_id=current_user.id, payload=payload)


@router.delete("/{record_id}", status_code=204)
def delete_health_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a health record."""
    delete_record(db, record_id, user_id=current_user.id)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.models.user import User
from app.services.report_service import generate_health_report, bulk_process_records

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate", status_code=202)
def trigger_report(
    report_type: str = "full",
    current_user: User = Depends(get_current_user),
):
    """
    Trigger async health report generation via Celery.
    Returns a task_id to poll for status.
    """
    task = generate_health_report.delay(current_user.id, report_type)
    return {
        "message": "Report generation started",
        "task_id": task.id,
        "status_url": f"/api/v1/reports/status/{task.id}",
    }


@router.get("/status/{task_id}")
def get_report_status(task_id: str, current_user: User = Depends(get_current_user)):
    """Poll the status of an async report task."""
    from app.core.celery_app import celery_app
    result = celery_app.AsyncResult(task_id)

    response = {"task_id": task_id, "status": result.status}
    if result.ready():
        response["result"] = result.get()
    return response


@router.post("/bulk-process", status_code=202)
def bulk_process(
    record_ids: list[int],
    current_user: User = Depends(get_current_user),
):
    """Queue multiple health records for async batch processing."""
    if len(record_ids) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 records per batch",
        )
    task = bulk_process_records.delay(record_ids)
    return {"message": "Batch job queued", "task_id": task.id, "record_count": len(record_ids)}

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.schemas.prediction import PredictionResponse, PredictionHistory
from app.services.prediction_service import run_prediction, get_user_predictions
from app.models.user import User

router = APIRouter(prefix="/predict", tags=["Cancer Prediction"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE_MB = 10


@router.post("/oral-cancer", response_model=PredictionResponse, status_code=201)
async def predict_oral_cancer(
    file: UploadFile = File(..., description="Lip or tongue image (JPEG/PNG)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a lip or tongue image and receive an AI-based oral cancer risk prediction.
    
    - Returns: prediction label (Cancer / Non-Cancer), confidence score, risk message
    - Model: CNN trained on oral tissue images
    - Result is stored and linked to the authenticated user
    """
    # Validate file type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"File type not supported. Use: {ALLOWED_CONTENT_TYPES}",
        )

    image_bytes = await file.read()

    # Validate file size
    if len(image_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {MAX_FILE_SIZE_MB}MB",
        )

    prediction = run_prediction(
        db=db,
        user_id=current_user.id,
        image_bytes=image_bytes,
        filename=file.filename or "upload.jpg",
    )
    return prediction


@router.get("/history", response_model=PredictionHistory)
def get_prediction_history(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all past predictions for the current user."""
    predictions = get_user_predictions(db, current_user.id, skip=skip, limit=limit)
    return PredictionHistory(total=len(predictions), predictions=predictions)

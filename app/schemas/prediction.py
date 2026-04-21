from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime


class PredictionResponse(BaseModel):
    id: int
    user_id: int
    image_filename: str
    prediction_label: str
    confidence_score: float
    raw_scores: Optional[Dict]
    model_version: str
    created_at: datetime
    risk_message: Optional[str] = None

    model_config = {"from_attributes": True}


class PredictionHistory(BaseModel):
    total: int
    predictions: list[PredictionResponse]

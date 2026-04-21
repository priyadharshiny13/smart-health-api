from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    image_filename = Column(String(255), nullable=False)
    prediction_label = Column(String(50), nullable=False)   # "Cancer" or "Non-Cancer"
    confidence_score = Column(Float, nullable=False)
    raw_scores = Column(JSON)                               # all class probabilities
    model_version = Column(String(20), default="1.0.0")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="predictions")

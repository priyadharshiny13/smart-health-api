import numpy as np
from sqlalchemy.orm import Session

from app.models.prediction import Prediction
from app.ml.model_loader import get_model, MODEL_CLASSES
from app.ml.preprocessor import preprocess_image, decode_prediction


RISK_MESSAGES = {
    "Cancer": (
        "⚠️ High risk detected. Please consult an oncologist immediately. "
        "This is an AI-assisted screening result and not a medical diagnosis."
    ),
    "Non-Cancer": (
        "✅ No significant risk detected. Continue regular check-ups. "
        "This is an AI-assisted screening result and not a medical diagnosis."
    ),
}


def run_prediction(db: Session, user_id: int, image_bytes: bytes, filename: str) -> Prediction:
    model = get_model()

    if model == "mock":
        # Mock prediction for development (no weights file needed)
        import random
        probs = [random.uniform(0.1, 0.9)]
        probs = [probs[0], 1 - probs[0]]
        result = {
            "label": MODEL_CLASSES[int(np.argmax(probs))],
            "confidence": round(max(probs), 4),
            "raw_scores": {cls: round(p, 4) for cls, p in zip(MODEL_CLASSES, probs)},
        }
    else:
        img_array = preprocess_image(image_bytes)
        raw_output = model.predict(img_array)
        result = decode_prediction(raw_output)

    prediction = Prediction(
        user_id=user_id,
        image_filename=filename,
        prediction_label=result["label"],
        confidence_score=result["confidence"],
        raw_scores=result["raw_scores"],
        model_version="1.0.0",
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    # Attach risk message (not stored in DB, added at response time)
    prediction.risk_message = RISK_MESSAGES[result["label"]]
    return prediction


def get_user_predictions(db: Session, user_id: int, skip: int = 0, limit: int = 20) -> list[Prediction]:
    return (
        db.query(Prediction)
        .filter(Prediction.user_id == user_id)
        .order_by(Prediction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

import numpy as np
from PIL import Image
import io
from app.core.config import settings

IMG_SIZE = settings.IMG_SIZE


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess raw image bytes for CNN inference.
    - Resize to IMG_SIZE x IMG_SIZE
    - Normalize pixel values to [0, 1]
    - Add batch dimension
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((IMG_SIZE, IMG_SIZE))
    arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)  # shape: (1, IMG_SIZE, IMG_SIZE, 3)


def decode_prediction(probabilities: np.ndarray) -> dict:
    """Convert raw model output to structured prediction result."""
    classes = ["Non-Cancer", "Cancer"]
    probs = probabilities[0].tolist()
    predicted_idx = int(np.argmax(probs))
    return {
        "label": classes[predicted_idx],
        "confidence": round(float(probs[predicted_idx]), 4),
        "raw_scores": {cls: round(float(p), 4) for cls, p in zip(classes, probs)},
    }

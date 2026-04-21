import os
import numpy as np
from loguru import logger
from app.core.config import settings

# Use a mock model if weights not present (for development/testing)
_model = None
MODEL_CLASSES = ["Non-Cancer", "Cancer"]


def load_model():
    """Load the CNN model. Falls back to mock predictions if weights not found."""
    global _model
    if _model is not None:
        return _model

    model_path = settings.MODEL_PATH
    if os.path.exists(model_path):
        try:
            import tensorflow as tf
            _model = tf.keras.models.load_model(model_path)
            logger.info(f"Model loaded from {model_path}")
        except Exception as e:
            logger.warning(f"Could not load model: {e}. Using mock predictor.")
            _model = "mock"
    else:
        logger.warning(f"Model weights not found at {model_path}. Using mock predictor.")
        _model = "mock"

    return _model


def get_model():
    return load_model()

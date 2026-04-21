from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so Alembic can detect them
from app.models.user import User  # noqa
from app.models.health_record import HealthRecord  # noqa
from app.models.prediction import Prediction  # noqa

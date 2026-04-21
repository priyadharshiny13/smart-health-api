"""
Run this script once to create all database tables.
Usage: python scripts/init_db.py
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.session import engine
from app.db.base import Base
from loguru import logger


def init_db():
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.success("All tables created successfully.")


if __name__ == "__main__":
    init_db()

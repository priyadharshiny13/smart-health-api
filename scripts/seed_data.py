"""
Seed the database with demo users and health records for development.
Usage: python scripts/seed_data.py
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
from app.services.user_service import create_user
from app.services.health_service import create_record
from app.schemas.user import UserCreate
from app.schemas.health_record import HealthRecordCreate
from app.models.user import UserRole
from app.models.health_record import RecordType
from loguru import logger


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Create admin
        admin = create_user(db, UserCreate(
            full_name="Admin User",
            email="admin@smarthealth.com",
            password="Admin@123",
            role=UserRole.admin,
        ))
        logger.info(f"Created admin: {admin.email}")

        # Create doctor
        doctor = create_user(db, UserCreate(
            full_name="Dr. Arjun Sharma",
            email="doctor@smarthealth.com",
            password="Doctor@123",
            role=UserRole.doctor,
        ))
        logger.info(f"Created doctor: {doctor.email}")

        # Create patient
        patient = create_user(db, UserCreate(
            full_name="Priya Dharshiny",
            email="patient@smarthealth.com",
            password="Patient@123",
            role=UserRole.patient,
        ))
        logger.info(f"Created patient: {patient.email}")

        # Seed health records for patient
        records = [
            HealthRecordCreate(
                record_type=RecordType.blood_test,
                title="Annual Blood Work Q1",
                description="Routine annual blood panel",
                blood_pressure="118/76",
                heart_rate=68,
                glucose_level=92.0,
                weight=58.5,
            ),
            HealthRecordCreate(
                record_type=RecordType.general,
                title="General Check-Up",
                description="Routine check-up — all normal",
                blood_pressure="120/80",
                heart_rate=72,
                temperature=36.7,
            ),
            HealthRecordCreate(
                record_type=RecordType.diagnosis,
                title="Vitamin D Deficiency",
                description="Mild Vitamin D deficiency noted. Supplement prescribed.",
                notes="Take 60,000 IU Vitamin D3 weekly for 8 weeks.",
            ),
        ]

        for r in records:
            rec = create_record(db, patient_id=patient.id, payload=r)
            logger.info(f"Created record: {rec.title}")

        logger.success("Seed complete!")
        logger.info("\n--- Demo Credentials ---")
        logger.info("Admin   : admin@smarthealth.com / Admin@123")
        logger.info("Doctor  : doctor@smarthealth.com / Doctor@123")
        logger.info("Patient : patient@smarthealth.com / Patient@123")

    except Exception as e:
        logger.error(f"Seed failed: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed()

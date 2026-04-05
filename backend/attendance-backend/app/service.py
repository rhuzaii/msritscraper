from sqlalchemy.orm import Session

from app.config import settings
from app import repository


class StudentNotFoundException(Exception):
    pass


def fetch_all_attendance(db: Session):
    return repository.get_all_attendance(db)


def fetch_risk_attendance(db: Session):
    threshold = settings.ATTENDANCE_THRESHOLD
    return repository.get_attendance_below_threshold(db, threshold)


def fetch_attendance_by_usn(db: Session, usn: str):
    records = repository.get_attendance_by_usn(db, usn)

    if not records:
        raise StudentNotFoundException(f"No attendance records found for USN: {usn}")

    return records
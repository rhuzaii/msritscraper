from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AttendanceRecord, Student


def get_all_attendance(db: Session):
    return _run_attendance_query(db)


def get_attendance_by_usn(db: Session, usn: str):
    return _run_attendance_query(db, usn=usn)


def get_attendance_below_threshold(db: Session, threshold: float):
    return _run_attendance_query(db, threshold=threshold)


def _run_attendance_query(db: Session, usn: str | None = None, threshold: float | None = None):
    stmt = (
        select(
            Student.usn.label("usn"),
            Student.name.label("name"),
            Student.semester.label("semester"),
            Student.registration_status.label("registration_status"),
            Student.backlogs_status.label("backlogs_status"),
            AttendanceRecord.subject_name.label("subject_name"),
            AttendanceRecord.course_type.label("course_type"),
            AttendanceRecord.attendance_percentage.label("attendance_percentage"),
            AttendanceRecord.attended_classes.label("attended_classes"),
            AttendanceRecord.total_classes.label("total_classes"),
            AttendanceRecord.cie_max_marks.label("cie_max_marks"),
            AttendanceRecord.cie_obtained_marks.label("cie_obtained_marks"),
            AttendanceRecord.scraped_at.label("scraped_at"),
        )
        .select_from(AttendanceRecord)
        .join(AttendanceRecord.student)
        .order_by(Student.usn, AttendanceRecord.subject_name, AttendanceRecord.id)
    )

    if usn is not None:
        stmt = stmt.where(Student.usn == usn)

    if threshold is not None:
        stmt = stmt.where(
            AttendanceRecord.attendance_percentage.is_not(None),
            AttendanceRecord.attendance_percentage < threshold
        )

    return [dict(row._mapping) for row in db.execute(stmt).all()]
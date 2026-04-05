from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        UniqueConstraint("teacher_id", "usn", name="students_teacher_id_usn_key"),
    )

    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="CASCADE"), nullable=True)
    name = Column(String(255), nullable=False)
    usn = Column(String(50), nullable=False, index=True)
    semester = Column(String(20), nullable=True)
    registration_status = Column(String(50), nullable=True)
    backlogs_status = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=True)

    attendance_records = relationship(
        "AttendanceRecord",
        back_populates="student",
    )


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_name = Column(String(255), nullable=False)
    course_type = Column(String(100), nullable=True)
    attendance_percentage = Column(Numeric(5, 2), nullable=True)
    total_classes = Column(Integer, nullable=True)
    attended_classes = Column(Integer, nullable=True)
    cie_max_marks = Column(Integer, nullable=True)
    cie_obtained_marks = Column(Integer, nullable=True)
    scraped_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="attendance_records")
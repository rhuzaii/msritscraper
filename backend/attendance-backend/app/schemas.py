from pydantic import BaseModel
from datetime import datetime


class AttendanceResponse(BaseModel):
    usn: str
    name: str
    semester: str | None = None
    registration_status: str | None = None
    backlogs_status: str | None = None
    subject_name: str
    course_type: str | None = None
    attendance_percentage: float | None = None
    attended_classes: int | None = None
    total_classes: int | None = None
    cie_max_marks: int | None = None
    cie_obtained_marks: int | None = None
    scraped_at: datetime | None = None

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    status: str
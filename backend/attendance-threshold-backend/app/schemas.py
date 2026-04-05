from pydantic import BaseModel

class AttendanceResponse(BaseModel):
    usn: str
    name: str
    subject_code: str
    subject_name: str
    attendance_percent: float
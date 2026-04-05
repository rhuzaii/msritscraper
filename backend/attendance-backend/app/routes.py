from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AttendanceResponse, HealthResponse
from app import service


router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=HealthResponse)
def health_check():
    return {"status": "UP"}


@router.get("/attendance/all", response_model=list[AttendanceResponse])
def get_all_attendance(db: Session = Depends(get_db)):
    return service.fetch_all_attendance(db)


@router.get("/attendance/risk", response_model=list[AttendanceResponse])
def get_risk_attendance(db: Session = Depends(get_db)):
    return service.fetch_risk_attendance(db)


@router.get("/attendance/{usn}", response_model=list[AttendanceResponse])
def get_attendance_by_usn(usn: str, db: Session = Depends(get_db)):
    return service.fetch_attendance_by_usn(db, usn)
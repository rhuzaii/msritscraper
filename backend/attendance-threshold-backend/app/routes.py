from fastapi import APIRouter
from app.service import get_low_attendance

router = APIRouter()

@router.get("/attendance/risk")
def get_risk():
    return get_low_attendance()
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from app.services.dashboard_service import dashboard_service, SummaryResponse, ChartsResponse, OverdueUserItem

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=SummaryResponse)
def dashboard_summary(db: Session = Depends(get_db)):
    return dashboard_service.get_summary(db)


@router.get("/charts", response_model=ChartsResponse)
def dashboard_charts(db: Session = Depends(get_db)):
    return dashboard_service.get_charts(db)


@router.get("/overdue-users", response_model=list[OverdueUserItem])
def overdue_users(db: Session = Depends(get_db)):
    return dashboard_service.get_overdue_users(db)
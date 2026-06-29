from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from app.schemas.loan_schema import LoanCreate, LoanRead
from app.schemas.equipment_schema import EquipmentRead
from app.services.loan_service import loan_service

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("/", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
def create_loan(loan: LoanCreate, db: Session = Depends(get_db)):
    return loan_service.create_loan(db, loan)


@router.get("/", response_model=list[LoanRead])
def list_loans(db: Session = Depends(get_db)):
    return loan_service.list_loans(db)


@router.get("/available-equipment", response_model=list[EquipmentRead])
def get_available_equipment(db: Session = Depends(get_db)):
    return loan_service.get_available_equipment(db)

@router.post("/{loan_id}/return", response_model=LoanRead)
def return_loan(loan_id: int, db: Session = Depends(get_db)):
    return loan_service.return_loan(db, loan_id)

@router.get("/{loan_id}", response_model=LoanRead)
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    return loan_service.get_loan(db, loan_id)
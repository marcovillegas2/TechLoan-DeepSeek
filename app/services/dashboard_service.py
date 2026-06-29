from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from app.models.equipment import Equipment
from app.models.loan import Loan
from app.models.borrower import Borrower


class SummaryResponse(BaseModel):
    total_equipment: int
    available_equipment: int
    loaned_equipment: int
    overdue_loans: int
    overdue_borrowers: int


class ChartsResponse(BaseModel):
    loans_by_status: dict
    equipment_by_status: dict


class OverdueUserItem(BaseModel):
    full_name: str
    dni: str
    equipment_name: str
    due_date: date
    days_overdue: int
    loan_status: str


class DashboardService:

    def get_summary(self, db: Session) -> SummaryResponse:
        today = date.today()
        total_equipment = db.query(Equipment).count()
        available = db.query(Equipment).filter(Equipment.status == "DISPONIBLE").count()
        loaned = db.query(Equipment).filter(Equipment.status == "PRESTADO").count()
        overdue_loans = db.query(Loan).filter(
            Loan.return_date == None,
            Loan.due_date < today
        ).count()
        overdue_borrowers = db.query(Loan.borrower_id).filter(
            Loan.return_date == None,
            Loan.due_date < today
        ).distinct().count()

        return SummaryResponse(
            total_equipment=total_equipment,
            available_equipment=available,
            loaned_equipment=loaned,
            overdue_loans=overdue_loans,
            overdue_borrowers=overdue_borrowers,
        )

    def get_charts(self, db: Session) -> ChartsResponse:
        loan_counts = db.query(Loan.status, func.count(Loan.id)).group_by(Loan.status).all()
        loan_dict = {"ACTIVO": 0, "DEVUELTO": 0, "VENCIDO": 0}
        for status, cnt in loan_counts:
            if status in loan_dict:
                loan_dict[status] = cnt

        equip_counts = db.query(Equipment.status, func.count(Equipment.id)).group_by(Equipment.status).all()
        equip_dict = {"DISPONIBLE": 0, "PRESTADO": 0}
        for status, cnt in equip_counts:
            if status in equip_dict:
                equip_dict[status] = cnt

        return ChartsResponse(
            loans_by_status=loan_dict,
            equipment_by_status=equip_dict
        )

    def get_overdue_users(self, db: Session) -> list[OverdueUserItem]:
        today = date.today()
        overdue_loans = db.query(Loan).filter(
            Loan.return_date == None,
            Loan.due_date < today
        ).all()

        result = []
        for loan in overdue_loans:
            borrower = loan.borrower
            equipment = loan.equipment
            days_overdue = (today - loan.due_date).days
            result.append(OverdueUserItem(
                full_name=borrower.full_name,
                dni=borrower.dni,
                equipment_name=equipment.name,
                due_date=loan.due_date,
                days_overdue=days_overdue,
                loan_status=loan.status
            ))
        return result


dashboard_service = DashboardService()
from sqlalchemy.orm import Session
from app.models.loan import Loan
from app.models.equipment import Equipment
from app.schemas.loan_schema import LoanCreate, LoanUpdate


class LoanRepository:

    def create(self, db: Session, data: LoanCreate) -> Loan:
        loan = Loan(**data.model_dump())
        db.add(loan)
        db.commit()
        db.refresh(loan)
        return loan

    def get_by_id(self, db: Session, loan_id: int) -> Loan | None:
        return db.query(Loan).filter(Loan.id == loan_id).first()

    def get_all(self, db: Session) -> list[Loan]:
        return db.query(Loan).all()

    def update(self, db: Session, loan_id: int, data: LoanUpdate) -> Loan | None:
        loan = self.get_by_id(db, loan_id)
        if not loan:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(loan, field, value)
        db.commit()
        db.refresh(loan)
        return loan

    def get_available_equipment(self, db: Session) -> list[Equipment]:
        return db.query(Equipment).filter(Equipment.status == "DISPONIBLE").all()


loan_repository = LoanRepository()
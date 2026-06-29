from datetime import date
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.loan_repository import loan_repository
from app.repositories.borrower_repository import borrower_repository
from app.models.equipment import Equipment
from app.schemas.loan_schema import LoanCreate, LoanRead
from app.schemas.equipment_schema import EquipmentRead


class LoanService:

    def create_loan(self, db: Session, data: LoanCreate) -> LoanRead:
        # Verificar existencia del equipo
        equipment = db.query(Equipment).filter(Equipment.id == data.equipment_id).first()
        if not equipment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Equipment not found"
            )

        # Verificar existencia del solicitante
        borrower = borrower_repository.get_by_id(db, data.borrower_id)
        if not borrower:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Borrower not found"
            )

        # Validar fechas
        if data.due_date <= data.loan_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="due_date must be later than loan_date"
            )

        # Validar que el equipo esté disponible
        if equipment.status != "DISPONIBLE":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Equipment is not available for loan"
            )

        # Crear préstamo con estado ACTIVO
        loan_data = data.model_dump()
        loan_data["status"] = "ACTIVO"
        loan_data.pop("return_date", None)  # asegurar que no venga
        loan = loan_repository.create(db, LoanCreate(**loan_data))

        # Cambiar estado del equipo a PRESTADO
        equipment.status = "PRESTADO"
        db.commit()
        db.refresh(loan)

        return LoanRead.model_validate(loan)

    def list_loans(self, db: Session) -> list[LoanRead]:
        loans = loan_repository.get_all(db)
        return [LoanRead.model_validate(loan) for loan in loans]

    def get_loan(self, db: Session, loan_id: int) -> LoanRead:
        loan = loan_repository.get_by_id(db, loan_id)
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        return LoanRead.model_validate(loan)

    def return_loan(self, db: Session, loan_id: int) -> LoanRead:
        loan = loan_repository.get_by_id(db, loan_id)
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )

        if loan.status != "ACTIVO":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only active loans can be returned"
            )

        # Registrar devolución
        loan.return_date = date.today()
        loan.status = "DEVUELTO"

        # Cambiar estado del equipo a DISPONIBLE
        equipment = db.query(Equipment).filter(Equipment.id == loan.equipment_id).first()
        if equipment:
            equipment.status = "DISPONIBLE"

        db.commit()
        db.refresh(loan)
        return LoanRead.model_validate(loan)

    def get_available_equipment(self, db: Session) -> list[EquipmentRead]:
        equipment_list = loan_repository.get_available_equipment(db)
        return [EquipmentRead.model_validate(eq) for eq in equipment_list]


loan_service = LoanService()
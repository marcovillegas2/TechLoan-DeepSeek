from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.borrower_repository import borrower_repository
from app.schemas.borrower_schema import BorrowerCreate, BorrowerUpdate, BorrowerRead


class BorrowerService:

    def create_borrower(self, db: Session, data: BorrowerCreate) -> BorrowerRead:
        existing = borrower_repository.get_by_dni(db, data.dni)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Borrower DNI already exists"
            )
        borrower = borrower_repository.create(db, data)
        return BorrowerRead.model_validate(borrower)

    def list_borrowers(self, db: Session) -> list[BorrowerRead]:
        borrowers = borrower_repository.get_all(db)
        return [BorrowerRead.model_validate(b) for b in borrowers]

    def get_borrower(self, db: Session, borrower_id: int) -> BorrowerRead:
        borrower = borrower_repository.get_by_id(db, borrower_id)
        if not borrower:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Borrower not found"
            )
        return BorrowerRead.model_validate(borrower)

    def update_borrower(self, db: Session, borrower_id: int, data: BorrowerUpdate) -> BorrowerRead:
        borrower = borrower_repository.get_by_id(db, borrower_id)
        if not borrower:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Borrower not found"
            )
        if data.dni and data.dni != borrower.dni:
            if borrower_repository.get_by_dni(db, data.dni):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Borrower DNI already exists"
                )
        updated = borrower_repository.update(db, borrower_id, data)
        return BorrowerRead.model_validate(updated)


borrower_service = BorrowerService()
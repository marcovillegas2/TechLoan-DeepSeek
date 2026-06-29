from sqlalchemy.orm import Session
from app.models.borrower import Borrower
from app.schemas.borrower_schema import BorrowerCreate, BorrowerUpdate


class BorrowerRepository:

    def create(self, db: Session, data: BorrowerCreate) -> Borrower:
        borrower = Borrower(**data.model_dump())
        db.add(borrower)
        db.commit()
        db.refresh(borrower)
        return borrower

    def get_by_id(self, db: Session, borrower_id: int) -> Borrower | None:
        return db.query(Borrower).filter(Borrower.id == borrower_id).first()

    def get_by_dni(self, db: Session, dni: str) -> Borrower | None:
        return db.query(Borrower).filter(Borrower.dni == dni).first()

    def get_all(self, db: Session) -> list[Borrower]:
        return db.query(Borrower).all()

    def update(self, db: Session, borrower_id: int, data: BorrowerUpdate) -> Borrower | None:
        borrower = self.get_by_id(db, borrower_id)
        if not borrower:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(borrower, field, value)
        db.commit()
        db.refresh(borrower)
        return borrower


borrower_repository = BorrowerRepository()
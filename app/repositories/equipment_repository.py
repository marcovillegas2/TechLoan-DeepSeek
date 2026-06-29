from sqlalchemy.orm import Session
from app.models.equipment import Equipment
from app.models.loan import Loan
from app.schemas.equipment_schema import EquipmentCreate, EquipmentUpdate


class EquipmentRepository:

    def create(self, db: Session, equipment_data: EquipmentCreate) -> Equipment:
        equipment = Equipment(**equipment_data.model_dump())
        db.add(equipment)
        db.commit()
        db.refresh(equipment)
        return equipment

    def get_by_id(self, db: Session, equipment_id: int) -> Equipment | None:
        return db.query(Equipment).filter(Equipment.id == equipment_id).first()

    def get_by_code(self, db: Session, code: str) -> Equipment | None:
        return db.query(Equipment).filter(Equipment.code == code).first()

    def get_all(self, db: Session) -> list[Equipment]:
        return db.query(Equipment).all()

    def update(self, db: Session, equipment_id: int, update_data: EquipmentUpdate) -> Equipment | None:
        equipment = self.get_by_id(db, equipment_id)
        if not equipment:
            return None
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(equipment, field, value)
        db.commit()
        db.refresh(equipment)
        return equipment

    def delete(self, db: Session, equipment_id: int) -> bool:
        equipment = self.get_by_id(db, equipment_id)
        if not equipment:
            return False
        db.delete(equipment)
        db.commit()
        return True

    def has_active_loans(self, db: Session, equipment_id: int) -> bool:
        active = db.query(Loan).filter(
            Loan.equipment_id == equipment_id,
            Loan.status == "ACTIVO",
            Loan.return_date == None
        ).first()
        return active is not None


equipment_repository = EquipmentRepository()
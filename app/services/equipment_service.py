from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.equipment_repository import equipment_repository
from app.schemas.equipment_schema import EquipmentCreate, EquipmentUpdate, EquipmentRead


class EquipmentService:

    def create_equipment(self, db: Session, data: EquipmentCreate) -> EquipmentRead:
        existing = equipment_repository.get_by_code(db, data.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Equipment code already exists"
            )
        equipment = equipment_repository.create(db, data)
        return EquipmentRead.model_validate(equipment)

    def list_equipment(self, db: Session) -> list[EquipmentRead]:
        items = equipment_repository.get_all(db)
        return [EquipmentRead.model_validate(item) for item in items]

    def get_equipment(self, db: Session, equipment_id: int) -> EquipmentRead:
        equipment = equipment_repository.get_by_id(db, equipment_id)
        if not equipment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Equipment not found"
            )
        return EquipmentRead.model_validate(equipment)

    def update_equipment(self, db: Session, equipment_id: int, data: EquipmentUpdate) -> EquipmentRead:
        equipment = equipment_repository.get_by_id(db, equipment_id)
        if not equipment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Equipment not found"
            )
        # Check code uniqueness if being updated
        if data.code and data.code != equipment.code:
            if equipment_repository.get_by_code(db, data.code):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Equipment code already exists"
                )
        updated = equipment_repository.update(db, equipment_id, data)
        return EquipmentRead.model_validate(updated)

    def delete_equipment(self, db: Session, equipment_id: int) -> None:
        equipment = equipment_repository.get_by_id(db, equipment_id)
        if not equipment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Equipment not found"
            )
        if equipment_repository.has_active_loans(db, equipment_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot delete equipment with active loans"
            )
        equipment_repository.delete(db, equipment_id)


equipment_service = EquipmentService()
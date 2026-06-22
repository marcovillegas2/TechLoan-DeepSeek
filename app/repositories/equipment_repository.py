from sqlalchemy.orm import Session
from app.models.equipment import Equipment
from app.schemas.equipment_schema import EquipmentCreate


class EquipmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, equipment_data: EquipmentCreate) -> Equipment:
        # Verificar si ya existe un equipo con el mismo nombre (opcional pero recomendado)
        existing = self.db.query(Equipment).filter(Equipment.name == equipment_data.name).first()
        if existing:
            raise ValueError(f"Ya existe un equipo con el nombre '{equipment_data.name}'")

        db_equipment = Equipment(
            name=equipment_data.name,
            description=equipment_data.description
        )
        self.db.add(db_equipment)
        self.db.commit()
        self.db.refresh(db_equipment)
        return db_equipment
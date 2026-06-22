from sqlalchemy.orm import Session
from app.repositories.equipment_repository import EquipmentRepository
from app.schemas.equipment_schema import EquipmentCreate, EquipmentResponse

class EquipmentService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EquipmentRepository(db)

    def create_equipment(self, equipment_data: EquipmentCreate) -> EquipmentResponse:
        # Validaciones adicionales (ej. longitud de nombre)
        if len(equipment_data.name.strip()) == 0:
            raise ValueError("El nombre no puede estar vacío")
        # El repositorio lanzará ValueError si el nombre ya existe
        try:
            new_equipment = self.repository.create(equipment_data)
        except ValueError as e:
            raise e  # se propaga al controlador
        return EquipmentResponse.model_validate(new_equipment)
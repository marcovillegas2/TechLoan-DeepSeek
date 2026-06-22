from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.equipment_service import EquipmentService
from app.schemas.equipment_schema import EquipmentCreate, EquipmentResponse

router = APIRouter(prefix="/equipos", tags=["Equipos"])

@router.post("/", response_model=EquipmentResponse, status_code=status.HTTP_201_CREATED)
def create_equipment(equipment: EquipmentCreate, db: Session = Depends(get_db)):
    service = EquipmentService(db)
    try:
        new_equipment = service.create_equipment(equipment)
        return new_equipment
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
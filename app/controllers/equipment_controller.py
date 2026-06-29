from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from app.schemas.equipment_schema import EquipmentCreate, EquipmentUpdate, EquipmentRead
from app.services.equipment_service import equipment_service

router = APIRouter(prefix="/equipment", tags=["equipment"])


@router.post("/", response_model=EquipmentRead, status_code=status.HTTP_201_CREATED)
def create_equipment(equipment: EquipmentCreate, db: Session = Depends(get_db)):
    return equipment_service.create_equipment(db, equipment)


@router.get("/", response_model=list[EquipmentRead])
def list_equipment(db: Session = Depends(get_db)):
    return equipment_service.list_equipment(db)


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(equipment_id: int, db: Session = Depends(get_db)):
    return equipment_service.get_equipment(db, equipment_id)


@router.put("/{equipment_id}", response_model=EquipmentRead)
def update_equipment(equipment_id: int, equipment: EquipmentUpdate, db: Session = Depends(get_db)):
    return equipment_service.update_equipment(db, equipment_id, equipment)


@router.delete("/{equipment_id}", status_code=status.HTTP_200_OK)
def delete_equipment(equipment_id: int, db: Session = Depends(get_db)):
    equipment_service.delete_equipment(db, equipment_id)
    return {"detail": "Equipment deleted successfully"}
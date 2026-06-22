from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class EquipmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nombre del equipo")
    description: Optional[str] = Field(None, max_length=255, description="Descripción opcional")

class EquipmentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
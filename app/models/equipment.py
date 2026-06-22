from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database.database import Base

class Equipment(Base):
    __tablename__ = "equipments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)  # nombre único para evitar duplicados
    description = Column(String, nullable=True)
    status = Column(String, default="disponible")       # valores: disponible, prestado, mantenimiento
    created_at = Column(DateTime(timezone=True), server_default=func.now())
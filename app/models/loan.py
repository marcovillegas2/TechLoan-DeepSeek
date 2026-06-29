from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Loan(Base):
    __tablename__ = "loan"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"), nullable=False)
    borrower_id = Column(Integer, ForeignKey("borrower.id"), nullable=False)
    loan_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=True)
    status = Column(String, nullable=False)  # ACTIVO, DEVUELTO, VENCIDO
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, nullable=True, onupdate=lambda: datetime.now(timezone.utc))

    equipment = relationship("Equipment", back_populates="loans")
    borrower = relationship("Borrower", back_populates="loans")

    def __repr__(self):
        return f"<Loan(id={self.id}, equipment_id={self.equipment_id}, borrower_id={self.borrower_id}, status='{self.status}')>"
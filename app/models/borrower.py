from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from database import Base


class Borrower(Base):
    __tablename__ = "borrower"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dni = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    department = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    loans = relationship("Loan", back_populates="borrower")

    def __repr__(self):
        return f"<Borrower(id={self.id}, dni='{self.dni}', full_name='{self.full_name}')>"
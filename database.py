import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

DATABASE_DIR = "database"
DATABASE_FILE = "techloan.db"
DATABASE_PATH = os.path.join(DATABASE_DIR, DATABASE_FILE)

os.makedirs(DATABASE_DIR, exist_ok=True)

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# importar modelos

from app.models import equipment, borrower, loan

# crear tablas

Base.metadata.create_all(bind=engine)
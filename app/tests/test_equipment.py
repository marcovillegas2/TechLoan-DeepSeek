import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.database import Base, get_db
from app.controllers.equipment_controller import router
from fastapi import FastAPI

# Configuración de la base de datos en memoria para pruebas
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Crear las tablas
Base.metadata.create_all(bind=engine)

# Override de la dependencia get_db
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Crear la app con el router
app = FastAPI()
app.include_router(router)
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_equipment_success():
    response = client.post(
        "/equipos/",
        json={"name": "Laptop HP", "description": "Core i5, 16GB RAM"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Laptop HP"
    assert data["description"] == "Core i5, 16GB RAM"
    assert data["status"] == "disponible"
    assert "id" in data
    assert "created_at" in data

def test_create_equipment_duplicate_name():
    # Primero creamos uno
    client.post("/equipos/", json={"name": "Proyector Epson"})
    # Intentamos crear otro con el mismo nombre
    response = client.post(
        "/equipos/",
        json={"name": "Proyector Epson", "description": "Otro proyector"}
    )
    assert response.status_code == 400
    assert "ya existe un equipo" in response.json()["detail"]

def test_create_equipment_missing_name():
    response = client.post(
        "/equipos/",
        json={"description": "Sin nombre"}
    )
    assert response.status_code == 422  # error de validación de Pydantic

def test_create_equipment_empty_name():
    response = client.post(
        "/equipos/",
        json={"name": "   "}
    )
    # Pydantic min_length=1 rechaza espacios en blanco, dará 422
    assert response.status_code == 422
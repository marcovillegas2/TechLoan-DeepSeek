import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db
from app.models.borrower import Borrower

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_borrower.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_tables():
    db = TestingSessionLocal()
    db.query(Borrower).delete()
    db.commit()
    db.close()
    yield


# TB1
def test_create_valid_borrower():
    payload = {
        "dni": "12345678",
        "full_name": "Juan Perez",
        "email": "juan@test.com",
        "phone": "999888777",
        "department": "Sistemas"
    }
    response = client.post("/borrowers/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["dni"] == "12345678"
    assert data["full_name"] == "Juan Perez"


# TB2
def test_create_duplicate_dni():
    payload = {"dni": "87654321", "full_name": "Maria Lopez", "email": "maria@test.com", "phone": "111222333", "department": "TI"}
    client.post("/borrowers/", json=payload)
    response = client.post("/borrowers/", json=payload)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


# TB3
def test_create_missing_field():
    payload = {"dni": "11223344", "full_name": "Carlos Ruiz", "email": "carlos@test.com", "phone": "444555666"}  # falta department
    response = client.post("/borrowers/", json=payload)
    assert response.status_code == 422


# TB4
def test_update_valid_borrower():
    create_payload = {"dni": "55667788", "full_name": "Ana Torres", "email": "ana@test.com", "phone": "777888999", "department": "RRHH"}
    post_resp = client.post("/borrowers/", json=create_payload)
    borrower_id = post_resp.json()["id"]

    update_payload = {"full_name": "Ana María Torres", "department": "Recursos Humanos"}
    response = client.put(f"/borrowers/{borrower_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Ana María Torres"
    assert data["department"] == "Recursos Humanos"
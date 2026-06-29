import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db
from app.models.equipment import Equipment
from app.models.borrower import Borrower
from app.models.loan import Loan

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_loan.db"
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
    db.query(Loan).delete()
    db.query(Borrower).delete()
    db.query(Equipment).delete()
    db.commit()
    db.close()
    yield


def _create_equipment(code="EQ001", name="Laptop", category="Equipos", status="DISPONIBLE"):
    payload = {"code": code, "name": name, "category": category, "status": status}
    return client.post("/equipment/", json=payload).json()


def _create_borrower(dni="12345678", full_name="Test User", email="test@test.com", phone="999999999", department="TI"):
    payload = {"dni": dni, "full_name": full_name, "email": email, "phone": phone, "department": department}
    return client.post("/borrowers/", json=payload).json()


# TL1
def test_create_loan_valid():
    equip = _create_equipment()
    borrower = _create_borrower()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": borrower["id"],
        "loan_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=5)),
        "status": "ACTIVO"  # el servicio lo fuerza, pero enviamos para cumplir esquema
    }
    response = client.post("/loans/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["equipment_id"] == equip["id"]
    assert data["status"] == "ACTIVO"
    # Verificar que el equipo pasó a PRESTADO
    eq_check = client.get(f"/equipment/{equip['id']}")
    assert eq_check.json()["status"] == "PRESTADO"


# TL2
def test_create_loan_unavailable_equipment():
    equip = _create_equipment(status="PRESTADO")
    borrower = _create_borrower()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": borrower["id"],
        "loan_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=3)),
        "status": "ACTIVO"
    }
    response = client.post("/loans/", json=payload)
    assert response.status_code == 409
    assert "not available" in response.json()["detail"]


# TL3
def test_create_loan_nonexistent_borrower():
    equip = _create_equipment()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": 999,
        "loan_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=2)),
        "status": "ACTIVO"
    }
    response = client.post("/loans/", json=payload)
    assert response.status_code == 404
    assert "Borrower not found" in response.json()["detail"]


# TL4
def test_create_loan_invalid_due_date():
    equip = _create_equipment()
    borrower = _create_borrower()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": borrower["id"],
        "loan_date": str(date.today()),
        "due_date": str(date.today() - timedelta(days=1)),
        "status": "ACTIVO"
    }
    response = client.post("/loans/", json=payload)
    assert response.status_code == 422
    assert "later" in response.json()["detail"]


# TL5
def test_return_active_loan():
    equip = _create_equipment()
    borrower = _create_borrower()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": borrower["id"],
        "loan_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=3)),
        "status": "ACTIVO"
    }
    loan_resp = client.post("/loans/", json=payload)
    loan_id = loan_resp.json()["id"]

    return_resp = client.post(f"/loans/{loan_id}/return")
    assert return_resp.status_code == 200
    data = return_resp.json()
    assert data["status"] == "DEVUELTO"
    assert data["return_date"] is not None
    # Verificar que el equipo volvió a DISPONIBLE
    eq_check = client.get(f"/equipment/{equip['id']}")
    assert eq_check.json()["status"] == "DISPONIBLE"


# TL6
def test_return_already_returned_loan():
    equip = _create_equipment()
    borrower = _create_borrower()
    payload = {
        "equipment_id": equip["id"],
        "borrower_id": borrower["id"],
        "loan_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=2)),
        "status": "ACTIVO"
    }
    loan_resp = client.post("/loans/", json=payload)
    loan_id = loan_resp.json()["id"]
    client.post(f"/loans/{loan_id}/return")  # primera devolución
    response = client.post(f"/loans/{loan_id}/return")  # segunda
    assert response.status_code == 409
    assert "active" in response.json()["detail"]


# TL7
def test_get_available_equipment():
    # Crear dos equipos, uno disponible y otro prestado
    eq1 = _create_equipment(code="DISP1", name="Equipo Disponible", status="DISPONIBLE")
    eq2 = _create_equipment(code="PREST1", name="Equipo Prestado", status="PRESTADO")
    # También crear un equipo disponible adicional
    eq3 = _create_equipment(code="DISP2", name="Otro Disponible", status="DISPONIBLE")

    response = client.get("/loans/available-equipment")
    assert response.status_code == 200
    data = response.json()
    ids = [eq["id"] for eq in data]
    assert eq1["id"] in ids
    assert eq3["id"] in ids
    assert eq2["id"] not in ids
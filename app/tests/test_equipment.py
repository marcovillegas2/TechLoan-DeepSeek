import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db
from app.models.equipment import Equipment
from app.models.loan import Loan

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_techloan.db"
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
def setup_and_teardown():
    # Clean tables before each test
    db = TestingSessionLocal()
    db.query(Loan).delete()
    db.query(Equipment).delete()
    db.commit()
    db.close()
    yield
    # Additional teardown if needed


# ---------------------- T1 ----------------------
def test_create_valid_equipment():
    payload = {
        "code": "EQ001",
        "name": "Laptop Dell",
        "category": "Computadoras",
        "status": "DISPONIBLE"
    }
    response = client.post("/equipment/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == "EQ001"
    assert data["name"] == "Laptop Dell"
    assert data["status"] == "DISPONIBLE"


# ---------------------- T2 ----------------------
def test_create_duplicate_code():
    payload = {"code": "EQ001", "name": "Laptop HP", "category": "Computadoras", "status": "DISPONIBLE"}
    client.post("/equipment/", json=payload)
    response = client.post("/equipment/", json=payload)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


# ---------------------- T3 ----------------------
def test_create_missing_name():
    payload = {"code": "EQ002", "category": "Proyectores", "status": "DISPONIBLE"}
    response = client.post("/equipment/", json=payload)
    assert response.status_code == 422


# ---------------------- T4 ----------------------
def test_create_invalid_status():
    payload = {"code": "EQ003", "name": "Monitor", "category": "Periféricos", "status": "MAINTENANCE"}
    response = client.post("/equipment/", json=payload)
    assert response.status_code == 422


# ---------------------- T5 ----------------------
def test_update_valid_equipment():
    # Create equipment first
    create_payload = {"code": "EQ004", "name": "Teclado", "category": "Periféricos", "status": "DISPONIBLE"}
    post_resp = client.post("/equipment/", json=create_payload)
    equip_id = post_resp.json()["id"]

    update_payload = {"name": "Teclado Mecánico", "category": "Periféricos Avanzados"}
    response = client.put(f"/equipment/{equip_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Teclado Mecánico"
    assert data["category"] == "Periféricos Avanzados"


# ---------------------- T6 ----------------------
def test_delete_equipment_without_active_loans():
    payload = {"code": "EQ005", "name": "Cable HDMI", "category": "Cables", "status": "DISPONIBLE"}
    post_resp = client.post("/equipment/", json=payload)
    equip_id = post_resp.json()["id"]

    response = client.delete(f"/equipment/{equip_id}")
    assert response.status_code == 200
    # Verify equipment no longer exists
    get_resp = client.get(f"/equipment/{equip_id}")
    assert get_resp.status_code == 404


# ---------------------- T7 ----------------------
def test_delete_equipment_with_active_loans():
    # Create equipment
    payload = {"code": "EQ006", "name": "Tablet", "category": "Móviles", "status": "PRESTADO"}
    post_resp = client.post("/equipment/", json=payload)
    equip_id = post_resp.json()["id"]

    # Manually create a borrower and an active loan (outside API since not yet implemented)
    db = TestingSessionLocal()
    from app.models.borrower import Borrower
    borrower = Borrower(dni="12345678", full_name="Test User", email="test@test.com", phone="999999999", department="TI")
    db.add(borrower)
    db.commit()
    db.refresh(borrower)

    from datetime import date
    loan = Loan(
        equipment_id=equip_id,
        borrower_id=borrower.id,
        loan_date=date.today(),
        due_date=date.today(),
        return_date=None,
        status="ACTIVO"
    )
    db.add(loan)
    db.commit()
    db.close()

    response = client.delete(f"/equipment/{equip_id}")
    assert response.status_code == 409
    assert "active loans" in response.json()["detail"]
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

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_dashboard.db"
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
def clean_db():
    db = TestingSessionLocal()
    db.query(Loan).delete()
    db.query(Borrower).delete()
    db.query(Equipment).delete()
    db.commit()
    db.close()
    yield


def _create_equipment(code, name, category, status):
    db = TestingSessionLocal()
    eq = Equipment(code=code, name=name, category=category, status=status)
    db.add(eq)
    db.commit()
    db.refresh(eq)
    db.close()
    return eq

def _create_borrower(dni, full_name, email, phone, department):
    db = TestingSessionLocal()
    b = Borrower(dni=dni, full_name=full_name, email=email, phone=phone, department=department)
    db.add(b)
    db.commit()
    db.refresh(b)
    db.close()
    return b

def _create_loan(equipment_id, borrower_id, loan_date, due_date, return_date=None, status="ACTIVO"):
    db = TestingSessionLocal()
    loan = Loan(
        equipment_id=equipment_id,
        borrower_id=borrower_id,
        loan_date=loan_date,
        due_date=due_date,
        return_date=return_date,
        status=status
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    db.close()
    return loan


# TD1
def test_summary_with_data():
    eq1 = _create_equipment("EQ1", "Laptop", "Computo", "DISPONIBLE")
    eq2 = _create_equipment("EQ2", "Proyector", "Video", "PRESTADO")
    b1 = _create_borrower("111", "Juan Perez", "juan@test.com", "999", "TI")
    b2 = _create_borrower("222", "Maria Gomez", "maria@test.com", "888", "RRHH")
    today = date.today()
    # Active loan (not overdue)
    _create_loan(eq2.id, b1.id, today - timedelta(days=2), today + timedelta(days=5))
    # Overdue loan
    _create_loan(eq2.id, b2.id, today - timedelta(days=10), today - timedelta(days=2))

    response = client.get("/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_equipment"] == 2
    assert data["available_equipment"] == 1
    assert data["loaned_equipment"] == 1
    assert data["overdue_loans"] == 1
    assert data["overdue_borrowers"] == 1


# TD2
def test_summary_empty():
    response = client.get("/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_equipment"] == 0
    assert data["available_equipment"] == 0
    assert data["loaned_equipment"] == 0
    assert data["overdue_loans"] == 0
    assert data["overdue_borrowers"] == 0


# TD3
def test_overdue_users():
    eq = _create_equipment("OV1", "Tablet", "Moviles", "PRESTADO")
    b = _create_borrower("555", "Carlos Ruiz", "carlos@test.com", "777", "Ventas")
    today = date.today()
    due_past = today - timedelta(days=3)
    _create_loan(eq.id, b.id, today - timedelta(days=10), due_past, status="ACTIVO")

    response = client.get("/dashboard/overdue-users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    user = data[0]
    assert user["full_name"] == "Carlos Ruiz"
    assert user["dni"] == "555"
    assert user["equipment_name"] == "Tablet"
    assert user["due_date"] == str(due_past)
    assert user["days_overdue"] == (today - due_past).days
    assert user["loan_status"] == "ACTIVO"


# TD4
def test_overdue_users_empty():
    response = client.get("/dashboard/overdue-users")
    assert response.status_code == 200
    assert response.json() == []


# TD5
def test_charts():
    eq1 = _create_equipment("C1", "Monitor", "Perifericos", "DISPONIBLE")
    eq2 = _create_equipment("C2", "Teclado", "Perifericos", "PRESTADO")
    b = _create_borrower("777", "Luisa", "l@test.com", "555", "Admin")
    today = date.today()
    _create_loan(eq2.id, b.id, today - timedelta(days=5), today + timedelta(days=5), status="ACTIVO")
    _create_loan(eq1.id, b.id, today - timedelta(days=20), today - timedelta(days=10), return_date=today - timedelta(days=10), status="DEVUELTO")
    _create_loan(eq2.id, b.id, today - timedelta(days=30), today - timedelta(days=5), return_date=None, status="VENCIDO")

    response = client.get("/dashboard/charts")
    assert response.status_code == 200
    data = response.json()
    loans_status = data["loans_by_status"]
    assert loans_status["ACTIVO"] == 1
    assert loans_status["DEVUELTO"] == 1
    assert loans_status["VENCIDO"] == 1

    equip_status = data["equipment_by_status"]
    assert equip_status["DISPONIBLE"] == 1
    assert equip_status["PRESTADO"] == 1
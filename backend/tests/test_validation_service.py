import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db import models
from app.services.validation_service import ValidationService

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

def test_overlapping_assignments(db_session):
    emp = models.Employee(employee_code="E101", full_name="John Doe", email="john@example.com")
    brand = models.Brand(name="BrandA")
    proc = models.Process(name="ProcA")
    db_session.add_all([emp, brand, proc])
    db_session.commit()
    a1 = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 1),
        end_date=date(2023, 5, 5),
    )
    db_session.add(a1)
    db_session.commit()
    a2 = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 4),
        end_date=date(2023, 5, 8),
    )
    db_session.add(a2)
    db_session.commit()
    svc = ValidationService(db_session)
    errs = svc._validate_assignments()
    assert any(e["type"] == "hard" and e["entity"] == "assignment" for e in errs)

def test_weekly_off_violation(db_session):
    emp = models.Employee(employee_code="E102", full_name="Alice", email="alice@example.com")
    brand = models.Brand(name="B1")
    proc = models.Process(name="P1")
    db_session.add_all([emp, brand, proc])
    db_session.commit()
    wo = models.WeeklyOff(employee_id=emp.id, day_of_week=4)
    db_session.add(wo)
    assign = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 5),
        end_date=date(2023, 5, 5),
    )
    db_session.add(assign)
    db_session.commit()
    svc = ValidationService(db_session)
    errs = svc._validate_weekly_offs()
    assert any(e["type"] == "hard" and e["entity"] == "assignment" for e in errs)

def test_availability_soft_and_hard(db_session):
    emp = models.Employee(employee_code="E103", full_name="Bob", email="bob@example.com")
    brand = models.Brand(name="B2")
    proc = models.Process(name="P2")
    db_session.add_all([emp, brand, proc])
    db_session.commit()
    av1 = models.EmployeeAvailability(employee_id=emp.id, date=date(2023,5,3), is_available=False)
    av2 = models.EmployeeAvailability(employee_id=emp.id, date=date(2023,5,4), is_available=True, preferred_off=True)
    db_session.add_all([av1, av2])
    assign = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023,5,3),
        end_date=date(2023,5,4),
    )
    db_session.add(assign)
    db_session.commit()
    svc = ValidationService(db_session)
    errs = svc._validate_availability()
    hard = [e for e in errs if e["type"] == "hard"]
    soft = [e for e in errs if e["type"] == "soft"]
    assert any(e["entity"] == "assignment" for e in hard)
    assert any(e["entity"] == "assignment" for e in soft)

def test_minimum_staffing_violation(db_session):
    emp1 = models.Employee(employee_code="E104", full_name="E1", email="e1@example.com")
    brand = models.Brand(name="B3")
    proc = models.Process(name="P3")
    db_session.add_all([emp1, brand, proc])
    db_session.commit()
    oc = models.OperatingCalendar(
        brand_id=brand.id,
        process_id=proc.id,
        day_of_week=0,
        is_working_day=True,
        minimum_staffing=2,
    )
    db_session.add(oc)
    assign = models.EmployeeAssignment(
        employee_id=emp1.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023,5,1),
        end_date=date(2023,5,1),
    )
    db_session.add(assign)
    db_session.commit()
    svc = ValidationService(db_session)
    errs = svc._validate_minimum_staffing()
    assert any(e["type"] == "hard" and "Insufficient staffing" in e["message"] for e in errs)

def test_approved_leave_overlap(db_session):
    emp = models.Employee(employee_code="E105", full_name="C", email="c@example.com")
    brand = models.Brand(name="B4")
    proc = models.Process(name="P4")
    db_session.add_all([emp, brand, proc])
    db_session.commit()
    assign = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023,5,10),
        end_date=date(2023,5,12),
    )
    leave = models.LeaveRequest(
        employee_id=emp.id,
        start_date=date(2023,5,11),
        end_date=date(2023,5,13),
        status="approved",
    )
    db_session.add_all([assign, leave])
    db_session.commit()
    svc = ValidationService(db_session)
    errs = svc._validate_leave_staffing()
    assert any(e["entity"] == "leave" for e in errs)

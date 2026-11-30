import os
os.environ.setdefault('DATABASE_URL', 'sqlite:///./test.db')

import sys
import traceback
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure project modules are importable
sys.path.append('backend')

from app.db.database import Base
from app.db import models
from app.services.validation_service import ValidationService

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

def run_test(func):
    gen = get_session()
    session = next(gen)
    try:
        func(session)
        print(f"{func.__name__}: PASS")
    except AssertionError as e:
        print(f"{func.__name__}: FAIL - AssertionError: {e}")
    except Exception as e:
        print(f"{func.__name__}: FAIL - Exception: {e}")
        traceback.print_exc()
    finally:
        try:
            gen.close()
        except Exception:
            pass

# Test functions (adapted from test_validation_service.py)

def test_overlapping_assignments(session):
    emp = models.Employee(employee_code="E101", full_name="John Doe", email="john@example.com")
    brand = models.Brand(name="BrandA")
    proc = models.Process(name="ProcA")
    session.add_all([emp, brand, proc])
    session.commit()
    a1 = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 1),
        end_date=date(2023, 5, 5),
    )
    session.add(a1)
    session.commit()
    a2 = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 4),
        end_date=date(2023, 5, 8),
    )
    session.add(a2)
    session.commit()
    svc = ValidationService(session)
    errs = svc._validate_assignments()
    assert any(e["type"] == "hard" and e["entity"] == "assignment" for e in errs)

def test_weekly_off_violation(session):
    emp = models.Employee(employee_code="E102", full_name="Alice", email="alice@example.com")
    brand = models.Brand(name="B1")
    proc = models.Process(name="P1")
    session.add_all([emp, brand, proc])
    session.commit()
    wo = models.WeeklyOff(employee_id=emp.id, day_of_week=4)
    session.add(wo)
    assign = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023, 5, 5),
        end_date=date(2023, 5, 5),
    )
    session.add(assign)
    session.commit()
    svc = ValidationService(session)
    errs = svc._validate_weekly_offs()
    assert any(e["type"] == "hard" and e["entity"] == "assignment" for e in errs)

def test_availability_soft_and_hard(session):
    emp = models.Employee(employee_code="E103", full_name="Bob", email="bob@example.com")
    brand = models.Brand(name="B2")
    proc = models.Process(name="P2")
    session.add_all([emp, brand, proc])
    session.commit()
    av1 = models.EmployeeAvailability(employee_id=emp.id, date=date(2023,5,3), is_available=False)
    av2 = models.EmployeeAvailability(employee_id=emp.id, date=date(2023,5,4), is_available=True, preferred_off=True)
    session.add_all([av1, av2])
    assign = models.EmployeeAssignment(
        employee_id=emp.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023,5,3),
        end_date=date(2023,5,4),
    )
    session.add(assign)
    session.commit()
    svc = ValidationService(session)
    errs = svc._validate_availability()
    hard = [e for e in errs if e["type"] == "hard"]
    soft = [e for e in errs if e["type"] == "soft"]
    assert any(e["entity"] == "assignment" for e in hard)
    assert any(e["entity"] == "assignment" for e in soft)

def test_minimum_staffing_violation(session):
    emp1 = models.Employee(employee_code="E104", full_name="E1", email="e1@example.com")
    brand = models.Brand(name="B3")
    proc = models.Process(name="P3")
    session.add_all([emp1, brand, proc])
    session.commit()
    oc = models.OperatingCalendar(
        brand_id=brand.id,
        process_id=proc.id,
        day_of_week=0,
        is_working_day=True,
        minimum_staffing=2,
    )
    session.add(oc)
    assign = models.EmployeeAssignment(
        employee_id=emp1.id,
        brand_id=brand.id,
        process_id=proc.id,
        start_date=date(2023,5,1),
        end_date=date(2023,5,1),
    )
    session.add(assign)
    session.commit()
    svc = ValidationService(session)
    errs = svc._validate_minimum_staffing()
    assert any(e["type"] == "hard" and "Insufficient staffing" in e["message"] for e in errs)

def test_approved_leave_overlap(session):
    emp = models.Employee(employee_code="E105", full_name="C", email="c@example.com")
    brand = models.Brand(name="B4")
    proc = models.Process(name="P4")
    session.add_all([emp, brand, proc])
    session.commit()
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
    session.add_all([assign, leave])
    session.commit()
    svc = ValidationService(session)
    errs = svc._validate_leave_staffing()
    assert any(e["entity"] == "leave" for e in errs)

if __name__ == "__main__":
    for test_func in [
        test_overlapping_assignments,
        test_weekly_off_violation,
        test_availability_soft_and_hard,
        test_minimum_staffing_violation,
        test_approved_leave_overlap,
    ]:
        run_test(test_func)

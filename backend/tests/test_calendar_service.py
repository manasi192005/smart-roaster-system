import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.db import models
from app.services.calendar_service import CalendarService

# Use an in‑memory SQLite DB for fast isolated tests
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

def test_working_day_regular_weekday(db_session):
    # No rules, should be working on Monday (weekday=0) and not on Sunday
    svc = CalendarService(db_session)
    assert svc.is_working_day(brand_id=1, process_id=1, target_date=date(2023, 5, 1))  # Monday
    assert not svc.is_working_day(brand_id=1, process_id=1, target_date=date(2023, 5, 7))  # Sunday

def test_operating_calendar_rule(db_session):
    # Define a non‑working Wednesday for brand 1, process 1
    oc = models.OperatingCalendar(
        brand_id=1,
        process_id=1,
        day_of_week=2,  # Wednesday
        is_working_day=False,
        minimum_staffing=2,
    )
    db_session.add(oc)
    db_session.commit()
    svc = CalendarService(db_session)
    assert not svc.is_working_day(1, 1, date(2023, 5, 3))  # Wednesday
    assert svc.minimum_staffing(1, 1, date(2023, 5, 3)) == 0  # Non-working day requires 0 staffing
    # Also test working day rule with minimum_staffing=2
    oc2 = models.OperatingCalendar(
        brand_id=1,
        process_id=1,
        day_of_week=3,  # Thursday
        is_working_day=True,
        minimum_staffing=2,
    )
    db_session.add(oc2)
    db_session.commit()
    assert svc.is_working_day(1, 1, date(2023, 5, 4))
    assert svc.minimum_staffing(1, 1, date(2023, 5, 4)) == 2

def test_public_holiday_overrides_working_day(db_session):
    # Holiday on a Monday should make it non‑working regardless of operating rule
    ph = models.PublicHoliday(
        holiday_date=date(2023, 5, 1),
        name="Labor Day",
        brand_id=None,
        process_id=None,
    )
    db_session.add(ph)
    db_session.commit()
    svc = CalendarService(db_session)
    assert not svc.is_working_day(1, 1, date(2023, 5, 1))
    # Minimum staffing should be 0 on a holiday
    assert svc.minimum_staffing(1, 1, date(2023, 5, 1)) == 0

def test_calendar_override_precedence(db_session):
    # Add a normal working rule for Friday
    oc = models.OperatingCalendar(
        brand_id=1,
        process_id=1,
        day_of_week=4,  # Friday
        is_working_day=True,
        minimum_staffing=3,
    )
    db_session.add(oc)
    # Add an override that disables work on that Friday and sets staffing 0
    ov = models.CalendarOverride(
        brand_id=1,
        process_id=1,
        override_date=date(2023, 5, 5),
        is_working_day=False,
        minimum_staffing=0,
    )
    db_session.add_all([oc, ov])
    db_session.commit()
    svc = CalendarService(db_session)
    assert not svc.is_working_day(1, 1, date(2023, 5, 5))
    assert svc.minimum_staffing(1, 1, date(2023, 5, 5)) == 0

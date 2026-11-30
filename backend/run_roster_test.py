import os
from datetime import date, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Set test DB env before importing Settings
os.environ.setdefault('DATABASE_URL', 'sqlite:///:memory:')
# Import project modules
from app.core.config import Settings
from app.db.database import Base
from app.db import models
from app.services.roster_service import RosterService

# Configure test settings (avoid loading .env secrets)
os.environ.setdefault('DATABASE_URL', 'sqlite:///:memory:')

# Create in-memory SQLite engine and session
engine = create_engine('sqlite:///:memory:')
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    # Create sample data
    brand = models.Brand(name='TestBrand')
    process = models.Process(name='TestProcess')
    employee = models.Employee(employee_code='E001', full_name='John Doe', email='john.doe@example.com')
    db.add_all([brand, process, employee])
    db.commit()
    db.refresh(brand)
    db.refresh(process)
    db.refresh(employee)
    # No availability, weekly off, or leave records – defaults allow work
    return db, brand.id, process.id, employee.id

def run_roster_test():
    db, brand_id, process_id, employee_id = init_db()
    service = RosterService(db)
    today = date.today()
    try:
        assignments, warnings = service.generate(plan_start=today, plan_end=today + timedelta(days=2))
        print('Roster generated successfully')
        print(f'Assignments count: {len(assignments)}')
        for a in assignments:
            print(f'Employee {a.employee_id} -> Brand {a.brand_id} Process {a.process_id} on {a.start_date}')
        if warnings:
            print('Warnings:', warnings)
    except Exception as e:
        print('Roster generation failed:', e)

if __name__ == '__main__':
    run_roster_test()

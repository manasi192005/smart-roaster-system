'''python
"""seed_data.py

Utility script to populate the development SQLite database with a small sample dataset.
It creates about 30 employee records together with related pods, brands, processes,
assignments, weekly offs, public holidays, and operating calendar rules.
Run it locally with:
    python backend/seed_data.py
The script is idempotent – it will not duplicate rows if they already exist.
"""

import random
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

# Import the SQLAlchemy Base and models from the app package
from app.db.database import engine, SessionLocal
from app.db import models

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def get_or_create(session: Session, model, defaults=None, **kwargs):
    """Get an existing instance or create a new one.
    Returns the instance and a boolean indicating whether it was created.
    """
    instance = session.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    params = dict(kwargs)
    if defaults:
        params.update(defaults)
    instance = model(**params)
    session.add(instance)
    session.flush()  # assign PK
    return instance, True

# ---------------------------------------------------------------------------
# Seed data
# ---------------------------------------------------------------------------

def seed():
    session = SessionLocal()
    try:
        # 1. Pods – we create 3 pods
        pod_names = ["Alpha", "Beta", "Gamma"]
        pods = []
        for name in pod_names:
            pod, _ = get_or_create(session, models.Pod, name=name)
            pods.append(pod)

        # 2. Brands – 2 brands
        brand_names = ["BrandX", "BrandY"]
        brands = []
        for name in brand_names:
            brand, _ = get_or_create(session, models.Brand, name=name)
            brands.append(brand)

        # 3. Processes – 2 processes
        process_names = ["Support", "Abandoned Cart"]
        processes = []
        for name in process_names:
            proc, _ = get_or_create(session, models.Process, name=name)
            processes.append(proc)

        # 4. Employees – create 30 employees if they don't already exist
        existing_emp_count = session.query(models.Employee).count()
        target_emp_count = 30
        for i in range(existing_emp_count + 1, target_emp_count + 1):
            emp_code = f"E{i:03d}"
            full_name = f"Employee {i}"
            email = f"employee{i}@example.com"
            pod = random.choice(pods)
            emp, _ = get_or_create(
                session,
                models.Employee,
                employee_code=emp_code,
                full_name=full_name,
                email=email,
                pod_id=pod.id,
                is_active=True,
            )
            # 5. Assign each employee to a random brand/process combination
            brand = random.choice(brands)
            process = random.choice(processes)
            # Use today as start date, end date None (open-ended)
            get_or_create(
                session,
                models.EmployeeAssignment,
                employee_id=emp.id,
                brand_id=brand.id,
                process_id=process.id,
                start_date=date.today(),
                end_date=None,
                is_primary=True,
            )
            # 6. Weekly off – Monday (0) for everyone if not already set
            get_or_create(
                session,
                models.WeeklyOff,
                employee_id=emp.id,
                day_of_week=0,
            )
            # 7. Availability – assume available for the next 30 days
            for offset in range(0, 30):
                av_date = date.today() + timedelta(days=offset)
                get_or_create(
                    session,
                    models.EmployeeAvailability,
                    employee_id=emp.id,
                    date=av_date,
                    is_available=True,
                    preferred_off=False,
                )

        # 8. Public holidays – a couple of sample holidays
        holidays = [
            (date(date.today().year, 1, 1), "New Year's Day"),
            (date(date.today().year, 12, 25), "Christmas Day"),
        ]
        for h_date, name in holidays:
            get_or_create(
                session,
                models.PublicHoliday,
                holiday_date=h_date,
                name=name,
                brand_id=None,
                process_id=None,
            )

        # 9. Operating calendar – default working days for each brand/process
        for brand in brands:
            for process in processes:
                for dow in range(0, 7):  # 0 = Monday, 6 = Sunday
                    is_working = dow < 5  # Monday‑Friday are working days
                    get_or_create(
                        session,
                        models.OperatingCalendar,
                        brand_id=brand.id,
                        process_id=process.id,
                        day_of_week=dow,
                        is_working_day=is_working,
                        minimum_staffing=1,
                    )

        session.commit()
        print("✅ Sample data seeded successfully.")
    except Exception as e:
        session.rollback()
        print(f"❌ Error seeding data: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    # Ensure the SQLite DB file exists (create tables if missing)
    Path("backend/roster.db").touch(exist_ok=True)
    models.Base.metadata.create_all(bind=engine)
    seed()
'''

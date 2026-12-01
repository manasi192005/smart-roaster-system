
import datetime
from sqlalchemy.orm import Session

from app.db.database import Base, engine, SessionLocal
from app.db import models


def seed_database(db: Session = None):
    """
    Safely populate the Smart Roster benchmark dataset.
    Reuses existing records and inserts only missing data.
    """

    own_session = db is None

    if own_session:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()

    try:
        print("Starting Smart Roster database seeding...")

        # --------------------------------------------------
        # HELPER: Get or create records using unique names
        # --------------------------------------------------
        def get_or_create_named(model, name, defaults):
            record = db.query(model).filter(
                model.name == name
            ).first()

            if record is None:
                record = model(name=name, **defaults)
                db.add(record)
                db.flush()
            else:
                for key, value in defaults.items():
                    setattr(record, key, value)

            return record

        # --------------------------------------------------
        # 1. PODS
        # --------------------------------------------------
        pod_names = [
            "Pod Alpha (Fashion & Apparel)",
            "Pod Beta (Beauty & Personal Care)",
            "Pod Gamma (Health, Food & Nutrition)",
            "Pod Delta (Home & Lifestyle)",
            "Pod Omega (Electronics & Activewear)",
        ]

        pods = [
            get_or_create_named(models.Pod, name, {})
            for name in pod_names
        ]

        # --------------------------------------------------
        # 2. PROCESSES
        # --------------------------------------------------
        process_data = [
            (
                "Customer Support (CS)",
                "Omnichannel customer queries, live chat, email and call support"
            ),
            (
                "Abandoned Cart Conversions (ACC)",
                "Proactive WhatsApp and tele-calling recovery of abandoned carts"
            ),
            (
                "Non-Delivery Report (NDR) Management",
                "Courier coordination, RTO reduction and address re-validation"
            ),
            (
                "Retention & Loyalty",
                "VIP customer outreach, win-back campaigns and NPS follow-ups"
            ),
        ]

        processes = [
            get_or_create_named(
                models.Process,
                name,
                {"description": description}
            )
            for name, description in process_data
        ]

        # --------------------------------------------------
        # 3. EMPLOYEES
        # --------------------------------------------------
        employee_data = [
            ("EMP001", "Rahul Sharma", "rahul.sharma@datastraw.ops", 0, True),
            ("EMP002", "Ananya Deshmukh", "ananya.d@datastraw.ops", 0, False),
            ("EMP003", "Karan Malhotra", "karan.m@datastraw.ops", 0, False),
            ("EMP004", "Ritu Sengupta", "ritu.s@datastraw.ops", 0, False),
            ("EMP005", "Devendra Singh", "devendra.s@datastraw.ops", 0, False),
            ("EMP006", "Pooja Hegde", "pooja.h@datastraw.ops", 0, False),

            ("EMP007", "Priya Patel", "priya.patel@datastraw.ops", 1, True),
            ("EMP008", "Rohan Mehta", "rohan.m@datastraw.ops", 1, False),
            ("EMP009", "Simran Kaur", "simran.k@datastraw.ops", 1, False),
            ("EMP010", "Aditya Nair", "aditya.n@datastraw.ops", 1, False),
            ("EMP011", "Tanvi Joshi", "tanvi.j@datastraw.ops", 1, False),
            ("EMP012", "Mohit Bansal", "mohit.b@datastraw.ops", 1, False),

            ("EMP013", "Amit Verma", "amit.verma@datastraw.ops", 2, True),
            ("EMP014", "Deepak Chopra", "deepak.c@datastraw.ops", 2, False),
            ("EMP015", "Snehal Patil", "snehal.p@datastraw.ops", 2, False),
            ("EMP016", "Varun Dhawan", "varun.d@datastraw.ops", 2, False),
            ("EMP017", "Kavita Reddy", "kavita.r@datastraw.ops", 2, False),
            ("EMP018", "Manish Pandey", "manish.p@datastraw.ops", 2, False),
            ("EMP019", "Isha Singhania", "isha.s@datastraw.ops", 2, False),

            ("EMP020", "Sneha Kulkarni", "sneha.k@datastraw.ops", 3, True),
            ("EMP021", "Arjun Kapoor", "arjun.k@datastraw.ops", 3, False),
            ("EMP022", "Neha Sharma", "neha.s@datastraw.ops", 3, False),
            ("EMP023", "Siddharth Rao", "siddharth.r@datastraw.ops", 3, False),
            ("EMP024", "Priyanka Roy", "priyanka.r@datastraw.ops", 3, False),
            ("EMP025", "Gaurav Joshi", "gaurav.j@datastraw.ops", 3, False),
            ("EMP026", "Aanchal Mittal", "aanchal.m@datastraw.ops", 3, False),

            ("EMP027", "Vikram Malhotra", "vikram.m@datastraw.ops", 4, True),
            ("EMP028", "Tara Sutaria", "tara.s@datastraw.ops", 4, False),
            ("EMP029", "Harshvardhan Rane", "harsh.r@datastraw.ops", 4, False),
            ("EMP030", "Meera Rajput", "meera.r@datastraw.ops", 4, False),
            ("EMP031", "Akash Ambani", "akash.a@datastraw.ops", 4, False),
            ("EMP032", "Shruti Haasan", "shruti.h@datastraw.ops", 4, False),
        ]

        employees = {}
        leads = {}

        for code, name, email, pod_idx, is_lead in employee_data:

            emp = db.query(models.Employee).filter(
                models.Employee.employee_code == code
            ).first()

            if emp is None:
                # Check whether the email belongs to another employee.
                emp = db.query(models.Employee).filter(
                    models.Employee.email == email
                ).first()

                if emp is not None and emp.employee_code != code:
                    raise ValueError(
                        f"Email {email} already belongs to "
                        f"employee {emp.employee_code}"
                    )

            if emp is None:
                emp = models.Employee(
                    employee_code=code,
                    full_name=name,
                    email=email,
                    pod_id=pods[pod_idx].id,
                    is_active=True,
                )
                db.add(emp)
            else:
                emp.full_name = name
                emp.email = email
                emp.pod_id = pods[pod_idx].id
                emp.is_active = True

            db.flush()

            employees[code] = emp

            if is_lead:
                leads[pod_idx] = emp

        # Assign pod leads after employee records exist.
        for pod_idx, lead in leads.items():
            pods[pod_idx].lead_employee_id = lead.id

        # --------------------------------------------------
        # 4. BRANDS
        # --------------------------------------------------
        brands_data = [
            ("GlowAura Beauty", "Clean skincare D2C brand"),
            ("NuPulse Active", "Athletic wear and gym supplements"),
            ("EcoNest Living", "Sustainable home decor and kitchenware"),
            ("UrbanKicks", "Streetwear sneakers and lifestyle accessories"),
            ("PureRoot Organics", "Cold-pressed oils and herbal pantry staples"),
            ("Velox Tech Gear", "Audio and mobile accessories"),
            ("SnackCraft Foods", "Healthy snacks and chips"),
            ("ZenChai Blends", "Artisanal tea and infusers"),
            ("BloomBox Flora", "Fresh floral arrangements"),
            ("NovaWear Kids", "Organic cotton children's clothing"),
            ("Apex Footwear", "High-volume national footwear brand"),
            ("Lumin Skin Clinic", "Premium dermatological skincare"),
        ]

        brands = [
            get_or_create_named(
                models.Brand,
                name,
                {"description": description, "is_active": True}
            )
            for name, description in brands_data
        ]

        # --------------------------------------------------
        # 5. EMPLOYEE ASSIGNMENTS
        # --------------------------------------------------
        def add_assignment(employee, brand, process, primary=True):
            existing = db.query(
                models.EmployeeAssignment
            ).filter(
                models.EmployeeAssignment.employee_id == employee.id,
                models.EmployeeAssignment.brand_id == brand.id,
                models.EmployeeAssignment.process_id == process.id,
                models.EmployeeAssignment.start_date.is_(None),
                models.EmployeeAssignment.end_date.is_(None),
            ).first()

            if existing is None:
                db.add(models.EmployeeAssignment(
                    employee_id=employee.id,
                    brand_id=brand.id,
                    process_id=process.id,
                    is_primary=primary,
                ))
            else:
                existing.is_primary = primary

        # Ten dedicated brands.
        for i in range(10):
            employee = employees[f"EMP{i + 2:03d}"]

            for process in processes:
                add_assignment(
                    employee, brands[i], process, True
                )

        # Apex Footwear.
        apex = brands[10]

        add_assignment(employees["EMP014"], apex, processes[0], True)
        add_assignment(employees["EMP015"], apex, processes[0], False)
        add_assignment(employees["EMP016"], apex, processes[1])
        add_assignment(employees["EMP017"], apex, processes[2])
        add_assignment(employees["EMP018"], apex, processes[3])
        add_assignment(employees["EMP019"], apex, processes[0], False)
        add_assignment(employees["EMP019"], apex, processes[2], False)

        # Lumin Skin Clinic.
        lumin = brands[11]

        add_assignment(employees["EMP021"], lumin, processes[0])
        add_assignment(employees["EMP021"], lumin, processes[1])
        add_assignment(employees["EMP022"], lumin, processes[2])
        add_assignment(employees["EMP023"], lumin, processes[3])
        add_assignment(employees["EMP024"], lumin, processes[0], False)

        # --------------------------------------------------
        # 6. OPERATING CALENDAR RULES
        # --------------------------------------------------
        for brand in brands:
            for process in processes:
                for day in range(7):

                    if (
                        brand.name in ["Apex Footwear", "Lumin Skin Clinic"]
                        and process == processes[0]
                    ):
                        working = True
                    elif brand.name == "PureRoot Organics":
                        working = day < 5
                    else:
                        working = day < 6

                    minimum = 1 if working else 0

                    existing = db.query(
                        models.OperatingCalendar
                    ).filter(
                        models.OperatingCalendar.brand_id == brand.id,
                        models.OperatingCalendar.process_id == process.id,
                        models.OperatingCalendar.day_of_week == day,
                    ).first()

                    if existing is None:
                        db.add(models.OperatingCalendar(
                            brand_id=brand.id,
                            process_id=process.id,
                            day_of_week=day,
                            is_working_day=working,
                            minimum_staffing=minimum,
                        ))
                    else:
                        existing.is_working_day = working
                        existing.minimum_staffing = minimum

        # --------------------------------------------------
        # 7. WEEKLY OFFS
        # --------------------------------------------------
        staggered_offs = {
            "EMP014": [1],
            "EMP015": [3],
            "EMP021": [2],
            "EMP006": [5, 6],
        }

        for code, employee in employees.items():
            offs = staggered_offs.get(code, [6])

            for day in offs:
                existing = db.query(models.WeeklyOff).filter(
                    models.WeeklyOff.employee_id == employee.id,
                    models.WeeklyOff.day_of_week == day,
                ).first()

                if existing is None:
                    db.add(models.WeeklyOff(
                        employee_id=employee.id,
                        day_of_week=day,
                    ))

        # --------------------------------------------------
        # 8. PUBLIC HOLIDAYS
        # --------------------------------------------------
        today = datetime.date.today()
        year = today.year

        holidays = [
            (datetime.date(year, 1, 26), "Republic Day"),
            (datetime.date(year, 5, 1), "May Day"),
            (datetime.date(year, 8, 15), "Independence Day"),
            (datetime.date(year, 10, 2), "Gandhi Jayanti"),
            (datetime.date(year, 11, 1), "Diwali Festive Holiday"),
            (datetime.date(year, 12, 25), "Christmas Day"),
        ]

        for holiday_date, name in holidays:
            existing = db.query(models.PublicHoliday).filter(
                models.PublicHoliday.holiday_date == holiday_date,
                models.PublicHoliday.name == name,
                models.PublicHoliday.brand_id.is_(None),
                models.PublicHoliday.process_id.is_(None),
            ).first()

            if existing is None:
                db.add(models.PublicHoliday(
                    holiday_date=holiday_date,
                    name=name,
                    brand_id=None,
                    process_id=None,
                ))

        # --------------------------------------------------
        # 9. APPROVED SAMPLE LEAVES
        # --------------------------------------------------
        leave_data = [
            (
                "EMP002",
                today + datetime.timedelta(days=2),
                today + datetime.timedelta(days=3),
                "Medical appointment",
            ),
            (
                "EMP016",
                today + datetime.timedelta(days=5),
                today + datetime.timedelta(days=5),
                "Family function",
            ),
        ]

        for code, start, end, reason in leave_data:
            employee = employees[code]

            existing = db.query(models.LeaveRequest).filter(
                models.LeaveRequest.employee_id == employee.id,
                models.LeaveRequest.start_date == start,
                models.LeaveRequest.end_date == end,
                models.LeaveRequest.reason == reason,
            ).first()

            if existing is None:
                db.add(models.LeaveRequest(
                    employee_id=employee.id,
                    start_date=start,
                    end_date=end,
                    reason=reason,
                    status="approved",
                ))
            else:
                existing.status = "approved"

        # --------------------------------------------------
        # 10. FINAL VALIDATION AND COMMIT
        # --------------------------------------------------
        db.flush()

        employee_count = db.query(models.Employee).count()
        pod_count = db.query(models.Pod).count()
        brand_count = db.query(models.Brand).count()
        process_count = db.query(models.Process).count()

        if employee_count < 32:
            raise ValueError(
                f"Expected at least 32 employees, found {employee_count}"
            )

        if pod_count < 5 or brand_count < 12 or process_count < 4:
            raise ValueError(
                "Some benchmark pods, brands or processes are missing."
            )

        db.commit()

        result = {
            "employees": employee_count,
            "pods": pod_count,
            "brands": brand_count,
            "processes": process_count,
        }

        print("Database seeding completed:", result)
        return result

    except Exception as e:
        db.rollback()
        print("Database seeding failed:", str(e))
        raise

    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    seed_database()

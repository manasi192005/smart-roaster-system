import datetime
from sqlalchemy.orm import Session
from app.db.database import Base, engine, SessionLocal
from app.db import models


def seed_database(db: Session = None):
    close_session = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        close_session = True

    try:
        # Clear existing data to ensure clean reproducible state if requested
        existing_emp_count = db.query(models.Employee).count()
        if existing_emp_count >= 30:
            print(f"Database already seeded with {existing_emp_count} employees.")
            return

        print("Seeding database with realistic D2C operations data...")

        # 1. Operational Pods
        pod_names = [
            "Pod Alpha (Fashion & Apparel)",
            "Pod Beta (Beauty & Personal Care)",
            "Pod Gamma (Health, Food & Nutrition)",
            "Pod Delta (Home & Lifestyle)",
            "Pod Omega (Electronics & Activewear)"
        ]
        pods = []
        for name in pod_names:
            pod = models.Pod(name=name)
            db.add(pod)
            pods.append(pod)
        db.commit()
        for pod in pods:
            db.refresh(pod)

        # 2. Operational Processes
        process_data = [
            ("Customer Support (CS)", "Omnichannel customer queries, live chat, email and call support"),
            ("Abandoned Cart Conversions (ACC)", "Proactive WhatsApp and tele-calling recovery of abandoned carts"),
            ("Non-Delivery Report (NDR) Management", "Real-time courier coordination, RTO reduction and address re-validation"),
            ("Retention & Loyalty", "VIP customer outreach, win-back campaigns and NPS review follow-ups")
        ]
        processes = []
        for name, desc in process_data:
            p = models.Process(name=name, description=desc)
            db.add(p)
            processes.append(p)
        db.commit()
        for p in processes:
            db.refresh(p)

        # 3. Employees (32 total employees, >= 30 required)
        # 5 Pod Leads + 27 Operations Specialists
        employee_data = [
            # Pod Alpha (idx 0)
            ("EMP001", "Rahul Sharma", "rahul.sharma@datastraw.ops", 0, True),     # Lead
            ("EMP002", "Ananya Deshmukh", "ananya.d@datastraw.ops", 0, False),
            ("EMP003", "Karan Malhotra", "karan.m@datastraw.ops", 0, False),
            ("EMP004", "Ritu Sengupta", "ritu.s@datastraw.ops", 0, False),
            ("EMP005", "Devendra Singh", "devendra.s@datastraw.ops", 0, False),
            ("EMP006", "Pooja Hegde", "pooja.h@datastraw.ops", 0, False),
            # Pod Beta (idx 1)
            ("EMP007", "Priya Patel", "priya.patel@datastraw.ops", 1, True),        # Lead
            ("EMP008", "Rohan Mehta", "rohan.m@datastraw.ops", 1, False),
            ("EMP009", "Simran Kaur", "simran.k@datastraw.ops", 1, False),
            ("EMP010", "Aditya Nair", "aditya.n@datastraw.ops", 1, False),
            ("EMP011", "Tanvi Joshi", "tanvi.j@datastraw.ops", 1, False),
            ("EMP012", "Mohit Bansal", "mohit.b@datastraw.ops", 1, False),
            # Pod Gamma (idx 2)
            ("EMP013", "Amit Verma", "amit.verma@datastraw.ops", 2, True),          # Lead
            ("EMP014", "Deepak Chopra", "deepak.c@datastraw.ops", 2, False),
            ("EMP015", "Snehal Patil", "snehal.p@datastraw.ops", 2, False),
            ("EMP016", "Varun Dhawan", "varun.d@datastraw.ops", 2, False),
            ("EMP017", "Kavita Reddy", "kavita.r@datastraw.ops", 2, False),
            ("EMP018", "Manish Pandey", "manish.p@datastraw.ops", 2, False),
            ("EMP019", "Isha Singhania", "isha.s@datastraw.ops", 2, False),
            # Pod Delta (idx 3)
            ("EMP020", "Sneha Kulkarni", "sneha.k@datastraw.ops", 3, True),        # Lead
            ("EMP021", "Arjun Kapoor", "arjun.k@datastraw.ops", 3, False),
            ("EMP022", "Neha Sharma", "neha.s@datastraw.ops", 3, False),
            ("EMP023", "Siddharth Rao", "siddharth.r@datastraw.ops", 3, False),
            ("EMP024", "Priyanka Roy", "priyanka.r@datastraw.ops", 3, False),
            ("EMP025", "Gaurav Joshi", "gaurav.j@datastraw.ops", 3, False),
            ("EMP026", "Aanchal Mittal", "aanchal.m@datastraw.ops", 3, False),
            # Pod Omega (idx 4)
            ("EMP027", "Vikram Malhotra", "vikram.m@datastraw.ops", 4, True),      # Lead
            ("EMP028", "Tara Sutaria", "tara.s@datastraw.ops", 4, False),
            ("EMP029", "Harshvardhan Rane", "harsh.r@datastraw.ops", 4, False),
            ("EMP030", "Meera Rajput", "meera.r@datastraw.ops", 4, False),
            ("EMP031", "Akash Ambani", "akash.a@datastraw.ops", 4, False),
            ("EMP032", "Shruti Haasan", "shruti.h@datastraw.ops", 4, False),
        ]

        employees = []
        lead_map = {}
        for code, name, email, pod_idx, is_lead in employee_data:
            emp = models.Employee(
                employee_code=code,
                full_name=name,
                email=email,
                pod_id=pods[pod_idx].id,
                is_active=True
            )
            db.add(emp)
            employees.append(emp)
            if is_lead:
                lead_map[pod_idx] = emp

        db.commit()
        for emp in employees:
            db.refresh(emp)

        # Assign pod leads
        for pod_idx, lead_emp in lead_map.items():
            pods[pod_idx].lead_employee_id = lead_emp.id
        db.commit()

        # 4. Brands (12 D2C Brands)
        # 80%+ Single-resource brands (10 brands) & ~20% Multi-resource brands (2 brands)
        brands_data = [
            ("GlowAura Beauty", "Clean skincare D2C brand"),
            ("NuPulse Active", "Athletic wear & gym supplements"),
            ("EcoNest Living", "Sustainable home decor & kitchenware"),
            ("UrbanKicks", "Streetwear sneakers and lifestyle accessories"),
            ("PureRoot Organics", "Cold-pressed oils and herbal pantry staples"),
            ("Velox Tech Gear", "Fast-charging audio & mobile accessories"),
            ("SnackCraft Foods", "Gourmet healthy snacks & chips"),
            ("ZenChai Blends", "Artisanal loose-leaf teas & infusers"),
            ("BloomBox Flora", "Direct-to-door fresh floral arrangements"),
            ("NovaWear Kids", "Organic cotton children's clothing"),
            # Multi-resource brands (Multiple employees for high volume / 365-day ops)
            ("Apex Footwear", "Flagship national footwear brand (High volume, 365-day support)"),
            ("Lumin Skin Clinic", "Premium dermatological skincare with multi-channel support")
        ]
        brands = []
        for name, desc in brands_data:
            b = models.Brand(name=name, description=desc, is_active=True)
            db.add(b)
            brands.append(b)
        db.commit()
        for b in brands:
            db.refresh(b)

        # 5. Base Resource Allocations (Employee Assignments)
        # Rule 1: 80% of brands (first 10) have ONE dedicated employee who handles all 4 processes
        for b_idx in range(10):
            brand = brands[b_idx]
            dedicated_emp = employees[b_idx + 1]  # skip EMP001 (lead)
            for proc in processes:
                assign = models.EmployeeAssignment(
                    employee_id=dedicated_emp.id,
                    brand_id=brand.id,
                    process_id=proc.id,
                    is_primary=True
                )
                db.add(assign)

        # Rule 2: Multi-resource brands
        # Brand 10: Apex Footwear (High Volume)
        # CS: EMP014 (Deepak) & EMP015 (Snehal) - overlapping CS coverage
        # ACC: EMP016 (Varun)
        # NDR: EMP017 (Kavita)
        # Retention: EMP018 (Manish)
        apex = brands[10]
        db.add(models.EmployeeAssignment(employee_id=employees[13].id, brand_id=apex.id, process_id=processes[0].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[14].id, brand_id=apex.id, process_id=processes[0].id, is_primary=False))
        db.add(models.EmployeeAssignment(employee_id=employees[15].id, brand_id=apex.id, process_id=processes[1].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[16].id, brand_id=apex.id, process_id=processes[2].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[17].id, brand_id=apex.id, process_id=processes[3].id, is_primary=True))

        # Brand 11: Lumin Skin Clinic (2-3 employees)
        # CS & ACC: EMP021 (Arjun)
        # NDR: EMP022 (Neha)
        # Retention: EMP023 (Siddharth)
        lumin = brands[11]
        db.add(models.EmployeeAssignment(employee_id=employees[20].id, brand_id=lumin.id, process_id=processes[0].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[20].id, brand_id=lumin.id, process_id=processes[1].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[21].id, brand_id=lumin.id, process_id=processes[2].id, is_primary=True))
        db.add(models.EmployeeAssignment(employee_id=employees[22].id, brand_id=lumin.id, process_id=processes[3].id, is_primary=True))

        # Backup / Floating assignments:
        # EMP019 (Isha) secondary floating backup for Apex Footwear (CS & NDR)
        db.add(models.EmployeeAssignment(employee_id=employees[18].id, brand_id=apex.id, process_id=processes[0].id, is_primary=False))
        db.add(models.EmployeeAssignment(employee_id=employees[18].id, brand_id=apex.id, process_id=processes[2].id, is_primary=False))

        # EMP024 (Priyanka) secondary backup for Lumin Skin
        db.add(models.EmployeeAssignment(employee_id=employees[23].id, brand_id=lumin.id, process_id=processes[0].id, is_primary=False))

        db.commit()

        # 6. Operating Calendar Rules
        for brand in brands:
            for proc in processes:
                for day in range(7):  # 0=Monday ... 6=Sunday
                    if brand.name == "Apex Footwear" and proc.name.startswith("Customer Support"):
                        is_working = True
                        min_staff = 1
                    elif brand.name == "Lumin Skin Clinic" and proc.name.startswith("Customer Support"):
                        is_working = True
                        min_staff = 1
                    elif brand.name == "PureRoot Organics":
                        is_working = (day < 5)  # Mon-Fri
                        min_staff = 1 if is_working else 0
                    else:
                        is_working = (day < 6)  # Mon-Sat
                        min_staff = 1 if is_working else 0

                    rule = models.OperatingCalendar(
                        brand_id=brand.id,
                        process_id=proc.id,
                        day_of_week=day,
                        is_working_day=is_working,
                        minimum_staffing=min_staff
                    )
                    db.add(rule)
        db.commit()

        # 7. Weekly Offs
        staggered_offs = {
            "EMP014": [1],  # Tuesday off
            "EMP015": [3],  # Thursday off
            "EMP021": [2],  # Wednesday off
            "EMP006": [5, 6],  # Saturday & Sunday off
        }
        for emp in employees:
            offs = staggered_offs.get(emp.employee_code, [6])  # Default Sunday off
            for off_day in offs:
                wo = models.WeeklyOff(employee_id=emp.id, day_of_week=off_day)
                db.add(wo)
        db.commit()

        # 8. Public Holidays
        today = datetime.date.today()
        current_year = today.year
        holidays_list = [
            (datetime.date(current_year, 1, 26), "Republic Day"),
            (datetime.date(current_year, 5, 1), "May Day"),
            (datetime.date(current_year, 8, 15), "Independence Day"),
            (datetime.date(current_year, 10, 2), "Gandhi Jayanti"),
            (datetime.date(current_year, 11, 1), "Diwali Festive Holiday"),
            (datetime.date(current_year, 12, 25), "Christmas Day"),
        ]
        for h_date, h_name in holidays_list:
            ph = models.PublicHoliday(
                holiday_date=h_date,
                name=h_name,
                brand_id=None,
                process_id=None
            )
            db.add(ph)
        db.commit()

        # 9. Planned Leaves
        start_leave = today + datetime.timedelta(days=2)
        end_leave = today + datetime.timedelta(days=3)
        leave1 = models.LeaveRequest(
            employee_id=employees[1].id,  # Ananya
            start_date=start_leave,
            end_date=end_leave,
            reason="Medical appointment",
            status="approved"
        )
        db.add(leave1)

        start_leave2 = today + datetime.timedelta(days=5)
        leave2 = models.LeaveRequest(
            employee_id=employees[15].id,  # Varun
            start_date=start_leave2,
            end_date=start_leave2,
            reason="Family function",
            status="approved"
        )
        db.add(leave2)

        db.commit()
        print(f"Successfully seeded database with {len(employees)} employees, {len(pods)} pods, and {len(brands)} brands.")

    except Exception as e:
        db.rollback()
        print("Failed to seed database:", e)
        raise e
    finally:
        if close_session:
            db.close()


if __name__ == "__main__":
    seed_database()

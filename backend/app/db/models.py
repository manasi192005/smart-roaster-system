
from sqlalchemy import (
    Column, Integer, String, Boolean, Date,
    ForeignKey, UniqueConstraint
)
from app.db.database import Base


# 1. Pods
class Pod(Base):
    __tablename__ = "pods"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    lead_employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)


# 2. Employees
class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    employee_code = Column(String(30), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    pod_id = Column(Integer, ForeignKey("pods.id"), nullable=True)
    is_active = Column(Boolean, default=True)


# 3. Brands
class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)


# 4. Processes
class Process(Base):
    __tablename__ = "processes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)


# 5. Employee Assignments
class EmployeeAssignment(Base):
    __tablename__ = "employee_assignments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False)
    process_id = Column(Integer, ForeignKey("processes.id"), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    is_primary = Column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "brand_id",
            "process_id",
            "start_date",
            "end_date",
            name="uq_employee_brand_process_dates",
        ),
    )


# 6. Employee Availability
class EmployeeAvailability(Base):
    __tablename__ = "employee_availability"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id"), nullable=False
    )
    date = Column(Date, nullable=False)
    is_available = Column(Boolean, default=True)
    preferred_off = Column(Boolean, default=False)


# 7. Leave Requests
class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id"), nullable=False
    )
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String(255), nullable=True)
    status = Column(String(20), default="pending")


# 8. Weekly Offs
class WeeklyOff(Base):
    __tablename__ = "weekly_offs"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id"), nullable=False
    )
    day_of_week = Column(Integer, nullable=False)
    # Monday = 0, Sunday = 6


 
# 9. Operating Calendar Rules
class OperatingCalendar(Base):
    __tablename__ = "operating_calendars"

    id = Column(Integer, primary_key=True, index=True)

    brand_id = Column(
        Integer, ForeignKey("brands.id"), nullable=False
    )

    process_id = Column(
        Integer, ForeignKey("processes.id"), nullable=False
    )

    # Monday = 0, Sunday = 6
    day_of_week = Column(Integer, nullable=False)

    is_working_day = Column(Boolean, default=True)

    minimum_staffing = Column(Integer, default=1)


# 10. Public Holidays
class PublicHoliday(Base):
    __tablename__ = "public_holidays"

    id = Column(Integer, primary_key=True, index=True)

    holiday_date = Column(Date, nullable=False)
    name = Column(String(150), nullable=False)

    # Null means the holiday applies to all brands/processes
    brand_id = Column(
        Integer, ForeignKey("brands.id"), nullable=True
    )

    process_id = Column(
        Integer, ForeignKey("processes.id"), nullable=True
    )


# 11. Calendar Date Overrides
class CalendarOverride(Base):
    __tablename__ = "calendar_overrides"

    id = Column(Integer, primary_key=True, index=True)

    brand_id = Column(
        Integer, ForeignKey("brands.id"), nullable=False
    )

    process_id = Column(
        Integer, ForeignKey("processes.id"), nullable=False
    )

    override_date = Column(Date, nullable=False)

    is_working_day = Column(Boolean, default=True)

    minimum_staffing = Column(Integer, default=1)

    reason = Column(String(255), nullable=True)
   

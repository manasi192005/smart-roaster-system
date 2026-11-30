"""Validation service for scheduling data.
Provides reusable checks used by the roster engine and an API endpoint.
Hard violations must be fixed before a roster can be generated; soft violations are
preferences that can be ignored or highlighted to the user.
"""

from datetime import date, timedelta
from typing import List, Dict

from sqlalchemy.orm import Session

from app.db import models
from app.services.calendar_service import CalendarService


class ValidationService:
    """Collects validation errors across assignments, leaves, availability, etc.
    Each error dict contains:
        - type: "hard" or "soft"
        - entity: e.g. "assignment", "leave", "weekly_off"
        - id: primary key of the offending record (if applicable)
        - message: human‑readable description
    """

    def __init__(self, db: Session):
        self.db = db
        self.calendar = CalendarService(db)

    # ---------------------------------------------------------------------
    # Helper utilities
    # ---------------------------------------------------------------------
    @staticmethod
    def _date_range(start: date | None, end: date | None) -> List[date]:
        """Return a list of dates inclusive of start and end.
        None is treated as an open bound (very early / very far future).
        For validation we limit the range to a reasonable window (365 days).
        """
        if start is None:
            start = date.min
        if end is None:
            end = date.max
        max_days = 365
        delta = (end - start).days
        if delta > max_days:
            delta = max_days
        return [start + timedelta(days=i) for i in range(delta + 1)]

    # ---------------------------------------------------------------------
    # Public validation entry points
    # ---------------------------------------------------------------------
    def validate_all(self) -> List[Dict]:
        errors: List[Dict] = []
        errors.extend(self._validate_assignments())
        errors.extend(self._validate_leave_staffing())
        errors.extend(self._validate_weekly_offs())
        errors.extend(self._validate_availability())
        errors.extend(self._validate_minimum_staffing())
        return errors

    # ---------------------------------------------------------------------
    # Individual checks
    # ---------------------------------------------------------------------
    def _validate_assignments(self) -> List[Dict]:
        """Validate each assignment for reference integrity and overlapping dates."""
        errs: List[Dict] = []
        assignments = self.db.query(models.EmployeeAssignment).all()
        for a in assignments:
            # reference checks
            if not self.db.query(models.Employee).filter(models.Employee.id == a.employee_id).first():
                errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                             "message": "Employee does not exist"})
            if not self.db.query(models.Brand).filter(models.Brand.id == a.brand_id).first():
                errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                             "message": "Brand does not exist"})
            if not self.db.query(models.Process).filter(models.Process.id == a.process_id).first():
                errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                             "message": "Process does not exist"})

            # overlapping assignments for the same employee
            other = self.db.query(models.EmployeeAssignment).filter(
                models.EmployeeAssignment.employee_id == a.employee_id,
                models.EmployeeAssignment.id != a.id,
            ).all()
            a_dates = self._date_range(a.start_date, a.end_date)
            for o in other:
                o_dates = self._date_range(o.start_date, o.end_date)
                if set(a_dates).intersection(o_dates):
                    errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                                 "message": f"Overlaps with assignment {o.id}"})
                    break
        return errs

    def _validate_leave_staffing(self) -> List[Dict]:
        """Approved leaves block staffing; ensure they are considered later.
        Here we flag any approved leave that overlaps with an assignment.
        """
        errs: List[Dict] = []
        leaves = self.db.query(models.LeaveRequest).filter(models.LeaveRequest.status == "approved").all()
        for l in leaves:
            assign_exists = self.db.query(models.EmployeeAssignment).filter(
                models.EmployeeAssignment.employee_id == l.employee_id,
                models.EmployeeAssignment.start_date <= l.end_date,
                models.EmployeeAssignment.end_date >= l.start_date,
            ).first()
            if assign_exists:
                errs.append({"type": "hard", "entity": "leave", "id": l.id,
                             "message": "Approved leave overlaps with an assignment"})
        return errs

    def _validate_weekly_offs(self) -> List[Dict]:
        """Ensure no assignment is scheduled on a day that is a weekly off for the employee."""
        errs: List[Dict] = []
        weekly_offs = self.db.query(models.WeeklyOff).all()
        off_map: Dict[int, set[int]] = {}
        for wo in weekly_offs:
            off_map.setdefault(wo.employee_id, set()).add(wo.day_of_week)
        assignments = self.db.query(models.EmployeeAssignment).all()
        for a in assignments:
            offs = off_map.get(a.employee_id, set())
            if not offs:
                continue
            for d in self._date_range(a.start_date, a.end_date):
                if d.weekday() in offs:
                    errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                                 "message": f"Scheduled on weekly off ({d.isoformat()})"})
                    break
        return errs

    def _validate_availability(self) -> List[Dict]:
        """Block assignments on days where employee marked unavailable.
        `preferred_off=True` is a soft violation.
        """
        errs: List[Dict] = []
        avail_records = self.db.query(models.EmployeeAvailability).all()
        avail_map: Dict[tuple[int, date], models.EmployeeAvailability] = {}
        for av in avail_records:
            avail_map[(av.employee_id, av.date)] = av
        assignments = self.db.query(models.EmployeeAssignment).all()
        for a in assignments:
            for d in self._date_range(a.start_date, a.end_date):
                av = avail_map.get((a.employee_id, d))
                if av:
                    if not av.is_available:
                        errs.append({"type": "hard", "entity": "assignment", "id": a.id,
                                     "message": f"Unavailable on {d.isoformat()}"})
                    elif av.preferred_off:
                        errs.append({"type": "soft", "entity": "assignment", "id": a.id,
                                     "message": f"Preferred off on {d.isoformat()}"})
        return errs

    def _validate_minimum_staffing(self) -> List[Dict]:
        """Check that each brand/process meets its minimum staffing for every date.
        Uses CalendarService to obtain required staffing. Violations are hard.
        """
        errs: List[Dict] = []
        assignments = self.db.query(models.EmployeeAssignment).all()
        staffing: Dict[tuple[int, int, date], int] = {}
        for a in assignments:
            for d in self._date_range(a.start_date, a.end_date):
                key = (a.brand_id, a.process_id, d)
                staffing[key] = staffing.get(key, 0) + 1
        for (brand_id, process_id, d), count in staffing.items():
            required = self.calendar.minimum_staffing(brand_id, process_id, d)
            if count < required:
                errs.append({"type": "hard", "entity": "staffing", "id": None,
                             "message": f"Insufficient staffing on {d.isoformat()} for brand {brand_id}, process {process_id}: {count}/{required}"})
        return errs

import datetime
import calendar
from typing import List, Tuple, Dict, Any, Optional

from sqlalchemy.orm import Session
from app.db import models
from app.services.calendar_service import CalendarService


class RosterService:
    """Production-ready Roster Scheduling Engine.
    Handles multi-brand operations, dedicated 80% single-resource brands,
    multi-resource brands, pod structures, 365-day schedules, weekly offs,
    approved leaves, availability preferences, and proactive conflict resolution.
    """

    def __init__(self, db: Session):
        self.db = db
        self.calendar_service = CalendarService(db)

    def _date_range(self, start: datetime.date, end: datetime.date) -> List[datetime.date]:
        days = (end - start).days + 1
        return [start + datetime.timedelta(days=i) for i in range(days)]

    def _get_employee_status(self, emp: models.Employee, target_date: datetime.date) -> Tuple[bool, str]:
        """Check if an employee is available to work on target_date.
        Returns (is_available, reason_if_not).
        """
        if not emp.is_active:
            return False, "Inactive employee"

        # 1. Check weekly off
        wo = self.db.query(models.WeeklyOff).filter(
            models.WeeklyOff.employee_id == emp.id,
            models.WeeklyOff.day_of_week == target_date.weekday()
        ).first()
        if wo:
            return False, "Weekly Off"

        # 2. Check approved leave
        leave = self.db.query(models.LeaveRequest).filter(
            models.LeaveRequest.employee_id == emp.id,
            models.LeaveRequest.status == "approved",
            models.LeaveRequest.start_date <= target_date,
            models.LeaveRequest.end_date >= target_date
        ).first()
        if leave:
            reason = f"Approved Leave ({leave.reason or 'Personal'})"
            return False, reason

        # 3. Check explicit availability
        av = self.db.query(models.EmployeeAvailability).filter(
            models.EmployeeAvailability.employee_id == emp.id,
            models.EmployeeAvailability.date == target_date
        ).first()
        if av and not av.is_available:
            return False, "Marked Unavailable"

        return True, "Available"

    def generate(
        self, plan_start: datetime.date, plan_end: datetime.date
    ) -> Tuple[List[models.EmployeeAssignment], List[str]]:
        """Generate monthly roster assignments.
        Returns (assignments, warnings).
        Attaches self.last_conflicts and self.last_stats for extended reporting.
        """
        warnings: List[str] = []
        conflicts: List[Dict[str, Any]] = []
        new_assignments: List[models.EmployeeAssignment] = []

        dates = self._date_range(plan_start, plan_end)
        brands = self.db.query(models.Brand).filter(models.Brand.is_active == True).all()
        processes = self.db.query(models.Process).all()
        all_employees = self.db.query(models.Employee).filter(models.Employee.is_active == True).all()
        emp_map = {e.id: e for e in all_employees}

        # Query all primary template allocations (start_date is None or is_primary=True)
        primary_allocations = self.db.query(models.EmployeeAssignment).filter(
            (models.EmployeeAssignment.start_date.is_(None)) | (models.EmployeeAssignment.is_primary == True)
        ).all()

        # Map (brand_id, process_id) -> list of assigned employee_ids
        brand_proc_emps: Dict[Tuple[int, int], List[int]] = {}
        for a in primary_allocations:
            brand_proc_emps.setdefault((a.brand_id, a.process_id), []).append(a.employee_id)

        # Track daily assignments to prevent double-booking: date -> set of assigned employee_ids
        daily_booked: Dict[datetime.date, set] = {d: set() for d in dates}

        # Pre-populate already existing committed assignments for these dates
        existing_commits = self.db.query(models.EmployeeAssignment).filter(
            models.EmployeeAssignment.start_date >= plan_start,
            models.EmployeeAssignment.end_date <= plan_end,
            models.EmployeeAssignment.start_date.isnot(None)
        ).all()
        for ec in existing_commits:
            if ec.start_date in daily_booked:
                daily_booked[ec.start_date].add(ec.employee_id)

        total_slots_needed = 0
        total_slots_filled = 0

        for current_date in dates:
            for brand in brands:
                for process in processes:
                    min_staff = self.calendar_service.minimum_staffing(
                        brand_id=brand.id, process_id=process.id, target_date=current_date
                    )
                    if min_staff <= 0:
                        continue

                    total_slots_needed += min_staff
                    assigned_count = 0
                    candidates = brand_proc_emps.get((brand.id, process.id), [])

                    # 1. Try primary assigned employees for this brand/process
                    for emp_id in candidates:
                        if assigned_count >= min_staff:
                            break
                        emp = emp_map.get(emp_id)
                        if not emp:
                            continue

                        avail, reason = self._get_employee_status(emp, current_date)
                        if avail and emp.id not in daily_booked[current_date]:
                            assignment = models.EmployeeAssignment(
                                employee_id=emp.id,
                                brand_id=brand.id,
                                process_id=process.id,
                                start_date=current_date,
                                end_date=current_date,
                                is_primary=True
                            )
                            new_assignments.append(assignment)
                            daily_booked[current_date].add(emp.id)
                            assigned_count += 1
                        elif not avail:
                            # If primary employee is off/leave, warn
                            warnings.append(
                                f"{emp.full_name} unavailable for {brand.name} - {process.name} on {current_date} ({reason})"
                            )

                    # 2. If needed, try available backup within the same operational Pod
                    if assigned_count < min_staff:
                        # Find which pod manages this brand through its primary employees
                        target_pod_id = None
                        if candidates and emp_map.get(candidates[0]):
                            target_pod_id = emp_map[candidates[0]].pod_id

                        pod_backups = [
                            e for e in all_employees
                            if (target_pod_id is None or e.pod_id == target_pod_id)
                            and e.id not in daily_booked[current_date]
                        ]

                        for backup_emp in pod_backups:
                            if assigned_count >= min_staff:
                                break
                            avail, _ = self._get_employee_status(backup_emp, current_date)
                            if avail:
                                assignment = models.EmployeeAssignment(
                                    employee_id=backup_emp.id,
                                    brand_id=brand.id,
                                    process_id=process.id,
                                    start_date=current_date,
                                    end_date=current_date,
                                    is_primary=False
                                )
                                new_assignments.append(assignment)
                                daily_booked[current_date].add(backup_emp.id)
                                assigned_count += 1
                                warnings.append(
                                    f"[Backup Assigned] {backup_emp.full_name} assigned to cover {brand.name} ({process.name}) on {current_date}"
                                )

                    # 3. If STILL unfilled, record a clear coverage gap / conflict
                    if assigned_count < min_staff:
                        shortfall = min_staff - assigned_count
                        conflicts.append({
                            "type": "coverage_gap",
                            "severity": "high",
                            "brand_id": brand.id,
                            "brand_name": brand.name,
                            "process_id": process.id,
                            "process_name": process.name,
                            "date": current_date.isoformat(),
                            "required_staff": min_staff,
                            "assigned_staff": assigned_count,
                            "shortfall": shortfall,
                            "message": f"Coverage Gap: {brand.name} has only {assigned_count}/{min_staff} required staff for {process.name} on {current_date}.",
                            "suggested_action": f"Assign available floating resource or adjust weekly-off schedule."
                        })

                    total_slots_filled += assigned_count

        self.last_conflicts = conflicts
        self.last_stats = {
            "total_slots_needed": total_slots_needed,
            "total_slots_filled": total_slots_filled,
            "coverage_percentage": round((total_slots_filled / total_slots_needed * 100), 1) if total_slots_needed > 0 else 100.0,
            "gap_count": len(conflicts)
        }

        return new_assignments, warnings

    def get_monthly_matrix(self, year: int, month: int) -> Dict[str, Any]:
        """Compile complete 5-view data model for the specified month."""
        _, last_day = calendar.monthrange(year, month)
        start_date = datetime.date(year, month, 1)
        end_date = datetime.date(year, month, last_day)
        dates = self._date_range(start_date, end_date)
        date_strs = [d.isoformat() for d in dates]

        pods = self.db.query(models.Pod).all()
        employees = self.db.query(models.Employee).all()
        brands = self.db.query(models.Brand).all()
        processes = self.db.query(models.Process).all()
        holidays = self.db.query(models.PublicHoliday).all()

        pod_map = {p.id: p for p in pods}
        brand_map = {b.id: b for b in brands}
        proc_map = {p.id: p for p in processes}
        emp_map = {e.id: e for e in employees}

        # Query all scheduled assignments in this month
        assignments = self.db.query(models.EmployeeAssignment).filter(
            models.EmployeeAssignment.start_date >= start_date,
            models.EmployeeAssignment.end_date <= end_date,
            models.EmployeeAssignment.start_date.isnot(None)
        ).all()

        # Query template primary assignments
        templates = self.db.query(models.EmployeeAssignment).filter(
            (models.EmployeeAssignment.start_date.is_(None)) | (models.EmployeeAssignment.is_primary == True)
        ).all()
        emp_brand_templates: Dict[int, List[Dict]] = {}
        for t in templates:
            b_name = brand_map[t.brand_id].name if t.brand_id in brand_map else "Unknown"
            p_name = proc_map[t.process_id].name if t.process_id in proc_map else "Unknown"
            emp_brand_templates.setdefault(t.employee_id, []).append({
                "brand_id": t.brand_id,
                "brand_name": b_name,
                "process_id": t.process_id,
                "process_name": p_name,
            })

        # Map employee daily assignments: emp_id -> date_str -> assignment_info
        emp_daily_assign: Dict[int, Dict[str, Any]] = {e.id: {} for e in employees}
        brand_daily_coverage: Dict[int, Dict[str, Any]] = {b.id: {} for b in brands}
        proc_daily_coverage: Dict[int, Dict[str, Any]] = {p.id: {} for p in processes}

        for a in assignments:
            d_str = a.start_date.isoformat()
            b = brand_map.get(a.brand_id)
            p = proc_map.get(a.process_id)
            b_name = b.name if b else "Brand"
            p_name = p.name if p else "Process"

            emp_daily_assign[a.employee_id][d_str] = {
                "assignment_id": a.id,
                "brand_id": a.brand_id,
                "brand_name": b_name,
                "process_id": a.process_id,
                "process_name": p_name,
                "is_primary": a.is_primary
            }

        # Pre-calculate employee statuses across all days
        emp_schedules = []
        for emp in employees:
            daily_status = {}
            p = pod_map.get(emp.pod_id)
            is_lead = (p and p.lead_employee_id == emp.id)

            for d in dates:
                d_str = d.isoformat()
                # Check assigned work
                if d_str in emp_daily_assign[emp.id]:
                    assign_info = emp_daily_assign[emp.id][d_str]
                    daily_status[d_str] = {
                        "status": "working",
                        "label": f"{assign_info['brand_name']}",
                        "process": assign_info['process_name'],
                        "brand_id": assign_info['brand_id'],
                        "process_id": assign_info['process_id'],
                    }
                    continue

                # Check status
                avail, reason = self._get_employee_status(emp, d)
                if not avail:
                    if "Weekly Off" in reason:
                        status_type = "weekly_off"
                    elif "Leave" in reason:
                        status_type = "leave"
                    else:
                        status_type = "unavailable"
                    daily_status[d_str] = {
                        "status": status_type,
                        "label": reason
                    }
                else:
                    daily_status[d_str] = {
                        "status": "standby",
                        "label": "Available Standby"
                    }

            emp_schedules.append({
                "id": emp.id,
                "employee_code": emp.employee_code,
                "full_name": emp.full_name,
                "email": emp.email,
                "pod_id": emp.pod_id,
                "pod_name": p.name if p else "Unassigned",
                "is_pod_lead": is_lead,
                "assigned_brands": emp_brand_templates.get(emp.id, []),
                "days": daily_status
            })

        # Calculate Brand Coverage matrix
        brand_schedules = []
        for brand in brands:
            daily_brand = {}
            for d in dates:
                d_str = d.isoformat()
                # Check CS (or primary process) requirements
                cs_proc = next((pr for pr in processes if "Customer Support" in pr.name), processes[0])
                is_working = self.calendar_service.is_working_day(brand.id, cs_proc.id, d)
                min_staff = self.calendar_service.minimum_staffing(brand.id, cs_proc.id, d)

                # Count assigned employees for this brand on this day
                assigned_emps = [
                    emp_map[a.employee_id].full_name
                    for a in assignments
                    if a.brand_id == brand.id and a.start_date == d and a.employee_id in emp_map
                ]

                status = "met"
                if not is_working:
                    status = "off"
                elif len(assigned_emps) < min_staff:
                    status = "gap"

                daily_brand[d_str] = {
                    "is_working": is_working,
                    "min_staff": min_staff,
                    "assigned_count": len(assigned_emps),
                    "assigned_names": assigned_emps,
                    "status": status
                }

            brand_schedules.append({
                "id": brand.id,
                "name": brand.name,
                "description": brand.description,
                "days": daily_brand
            })

        # Return comprehensive matrix data
        return {
            "year": year,
            "month": month,
            "month_name": calendar.month_name[month],
            "dates": date_strs,
            "employees": emp_schedules,
            "brands": brand_schedules,
            "pods": [{"id": p.id, "name": p.name, "lead_id": p.lead_employee_id} for p in pods],
            "processes": [{"id": pr.id, "name": pr.name} for pr in processes],
            "holidays": [{"name": h.name, "date": h.holiday_date.isoformat()} for h in holidays if h.holiday_date.month == month]
        }

    def simulate_change(
        self, employee_id: int, target_date: datetime.date, change_type: str = "leave", reason: str = "Unplanned Emergency"
    ) -> Dict[str, Any]:
        """Evaluate impact of an availability or leave change after a roster is generated (Requirement F)."""
        emp = self.db.query(models.Employee).filter(models.Employee.id == employee_id).first()
        if not emp:
            raise ValueError(f"Employee {employee_id} not found")

        # Find any assignment for this employee on target_date
        current_assign = self.db.query(models.EmployeeAssignment).filter(
            models.EmployeeAssignment.employee_id == emp.id,
            models.EmployeeAssignment.start_date <= target_date,
            models.EmployeeAssignment.end_date >= target_date
        ).first()

        brand = self.db.query(models.Brand).filter(models.Brand.id == current_assign.brand_id).first() if current_assign else None
        process = self.db.query(models.Process).filter(models.Process.id == current_assign.process_id).first() if current_assign else None

        # Check if the brand is single-resource or multi-resource
        is_single_resource = True
        other_brand_staff = []
        if brand:
            # Query permanent primary team allocated to this brand (templates)
            primary_allocations = self.db.query(models.EmployeeAssignment).filter(
                models.EmployeeAssignment.brand_id == brand.id,
                models.EmployeeAssignment.employee_id != emp.id,
                models.EmployeeAssignment.is_primary == True,
                models.EmployeeAssignment.start_date.is_(None)
            ).all()
            other_brand_emp_ids = list(set([a.employee_id for a in primary_allocations]))
            other_brand_staff = self.db.query(models.Employee).filter(models.Employee.id.in_(other_brand_emp_ids)).all()
            if len(other_brand_staff) > 0:
                is_single_resource = False

        # Find available backup options in the same pod
        available_backups = []
        if emp.pod_id:
            pod_members = self.db.query(models.Employee).filter(
                models.Employee.pod_id == emp.pod_id,
                models.Employee.id != emp.id,
                models.Employee.is_active == True
            ).all()

            for pm in pod_members:
                avail, _ = self._get_employee_status(pm, target_date)
                booked = self.db.query(models.EmployeeAssignment).filter(
                    models.EmployeeAssignment.employee_id == pm.id,
                    models.EmployeeAssignment.start_date <= target_date,
                    models.EmployeeAssignment.end_date >= target_date
                ).first()
                if avail and not booked:
                    available_backups.append({
                        "id": pm.id,
                        "employee_code": pm.employee_code,
                        "full_name": pm.full_name,
                        "email": pm.email,
                        "status": "Available (No active shift)"
                    })
                elif avail and booked and len(available_backups) < 3:
                    available_backups.append({
                        "id": pm.id,
                        "employee_code": pm.employee_code,
                        "full_name": pm.full_name,
                        "email": pm.email,
                        "status": "Pod Teammate (Available for Shift Swap)"
                    })

        severity = "CRITICAL" if (is_single_resource and current_assign) else ("MEDIUM" if current_assign else "LOW")
        analysis = (
            f"Employee {emp.full_name} is the SOLE dedicated specialist for '{brand.name}'. Making them unavailable on {target_date} leaves the brand with 0 coverage!"
            if is_single_resource and brand else
            (f"Employee {emp.full_name} is part of multi-resource brand '{brand.name}'. Evaluating remaining {len(other_brand_staff)} teammates to maintain minimum coverage."
             if brand else f"{emp.full_name} has no scheduled shift on {target_date}.")
        )

        return {
            "employee_id": emp.id,
            "employee_name": emp.full_name,
            "date": target_date.isoformat(),
            "change_type": change_type,
            "severity": severity,
            "affected_brand": brand.name if brand else None,
            "affected_process": process.name if process else None,
            "is_single_resource_brand": is_single_resource,
            "analysis": analysis,
            "remaining_brand_staff_count": len(other_brand_staff),
            "available_pod_backups": available_backups,
            "recommended_action": (
                f"Reassign available pod backup '{available_backups[0]['full_name']}' to maintain coverage."
                if available_backups else "Escalate to Pod Lead or Operations Manager for cross-pod coverage."
            )
        }

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db, models, schemas
from datetime import datetime

router = APIRouter(prefix="/api", tags=["RosterEdit"])

@router.post("/roster/edit_cell", status_code=status.HTTP_200_OK)
def edit_roster_cell(
    employee_id: int,
    date: str,
    status: str,
    brand_id: int | None = None,
    process_id: int | None = None,
    db: Session = Depends(get_db),
):
    """Edit a single roster cell.
    * Creates or updates a Shift for the given employee/date.
    * Validates against coverage rules using existing RosterService helpers.
    Returns the updated shift and any conflict messages.
    """
    # Parse date string
    try:
        shift_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format, use YYYY-MM-DD")

    # Fetch or create the shift record
    shift = (
        db.query(models.Shift)
        .filter(models.Shift.employee_id == employee_id, models.Shift.date == shift_date)
        .first()
    )
    if not shift:
        # create a placeholder shift – brand/process may be None for now
        shift = models.Shift(
            employee_id=employee_id,
            date=shift_date,
            status=status,
            brand_id=brand_id,
            process_id=process_id,
        )
        db.add(shift)
    else:
        # Update existing fields
        shift.status = status
        if brand_id is not None:
            shift.brand_id = brand_id
        if process_id is not None:
            shift.process_id = process_id

    # Commit provisional change to run validation
    db.commit()
    db.refresh(shift)

    # Validate the single change (re‑use RosterService.validate_change if exists)
    from app.services.roster_service import RosterService
    try:
        conflicts = RosterService(db).validate_change(employee_id=employee_id, date=shift_date)
    except Exception as e:
        # If validation raises, rollback the change
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "shift": {
            "id": shift.id,
            "employee_id": shift.employee_id,
            "date": shift.date.isoformat(),
            "status": shift.status,
            "brand_id": shift.brand_id,
            "process_id": shift.process_id,
        },
        "conflicts": conflicts,
    }

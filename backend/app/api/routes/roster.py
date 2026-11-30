from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import models
from app.schemas.roster import (
    RosterGenerateRequest,
    RosterGenerateResponse,
    AssignmentResponse,
    SimulateChangeRequest,
    SimulateChangeResponse,
)
from app.services.roster_service import RosterService

router = APIRouter(prefix="/roster", tags=["Roster"])


@router.post("/generate", response_model=RosterGenerateResponse)
def generate_roster(request: RosterGenerateRequest, db: Session = Depends(get_db)):
    try:
        service = RosterService(db)
        assignments, warnings = service.generate(request.start_date, request.end_date)
        
        # Persist new assignments
        db.add_all(assignments)
        db.commit()
        for a in assignments:
            db.refresh(a)

        response_assignments = [
            AssignmentResponse(
                id=a.id,
                employee_id=a.employee_id,
                brand_id=a.brand_id,
                process_id=a.process_id,
                start_date=a.start_date,
                end_date=a.end_date,
                is_primary=a.is_primary,
            )
            for a in assignments
        ]

        conflicts = getattr(service, "last_conflicts", [])
        stats = getattr(service, "last_stats", None)

        return RosterGenerateResponse(
            assignments=response_assignments,
            warnings=warnings,
            conflicts=conflicts,
            stats=stats
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        print("Roster generation error:", e)
        raise HTTPException(status_code=500, detail=f"Roster generation failed: {str(e)}")


@router.get("/monthly")
def get_monthly_matrix(
    year: int = Query(..., description="Year, e.g. 2026"),
    month: int = Query(..., description="Month 1-12"),
    db: Session = Depends(get_db)
):
    try:
        service = RosterService(db)
        return service.get_monthly_matrix(year, month)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulate-change", response_model=SimulateChangeResponse)
def simulate_schedule_change(request: SimulateChangeRequest, db: Session = Depends(get_db)):
    try:
        service = RosterService(db)
        result = service.simulate_change(
            employee_id=request.employee_id,
            target_date=request.date,
            change_type=request.change_type,
            reason=request.reason or "Unplanned absence"
        )
        return SimulateChangeResponse(**result)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/clear")
def clear_roster_assignments(
    start_date: date = Query(..., description="Start date to clear"),
    end_date: date = Query(..., description="End date to clear"),
    db: Session = Depends(get_db)
):
    """Clear generated daily assignments for a date range to allow clean re-generation."""
    count = db.query(models.EmployeeAssignment).filter(
        models.EmployeeAssignment.start_date >= start_date,
        models.EmployeeAssignment.end_date <= end_date,
        models.EmployeeAssignment.start_date.isnot(None)
    ).delete()
    db.commit()
    return {"message": f"Successfully cleared {count} scheduled assignments between {start_date} and {end_date}."}

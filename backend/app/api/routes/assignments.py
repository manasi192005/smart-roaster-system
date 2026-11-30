
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import (
    EmployeeAssignment, Employee, Brand, Process
)
from app.schemas.assignment import (
    AssignmentCreate, AssignmentUpdate, AssignmentResponse
)

router = APIRouter(
    prefix="/assignments",
    tags=["Employee Assignments"]
)


# CREATE ASSIGNMENT
@router.post("/", response_model=AssignmentResponse, status_code=201)
def create_assignment(
    data: AssignmentCreate,
    db: Session = Depends(get_db)
):
    # Check whether employee exists
    employee = db.query(Employee).filter(
        Employee.id == data.employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Check whether brand exists
    brand = db.query(Brand).filter(
        Brand.id == data.brand_id
    ).first()

    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    # Check whether process exists
    process = db.query(Process).filter(
        Process.id == data.process_id
    ).first()

    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    # Check duplicate assignment
    existing = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.employee_id == data.employee_id,
        EmployeeAssignment.brand_id == data.brand_id,
        EmployeeAssignment.process_id == data.process_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This assignment already exists"
        )

    # Validate dates
    if data.start_date and data.end_date:
        if data.end_date < data.start_date:
            raise HTTPException(
                status_code=400,
                detail="End date cannot be before start date"
            )

    assignment = EmployeeAssignment(**data.model_dump())

    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    return assignment


# GET ALL ASSIGNMENTS
@router.get("/", response_model=list[AssignmentResponse])
def get_assignments(db: Session = Depends(get_db)):
    return db.query(EmployeeAssignment).all()


# GET ASSIGNMENT BY ID
@router.get("/{assignment_id}", response_model=AssignmentResponse)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    return assignment


# UPDATE ASSIGNMENT
@router.put("/{assignment_id}", response_model=AssignmentResponse)
def update_assignment(
    assignment_id: int,
    data: AssignmentUpdate,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    updates = data.model_dump(exclude_unset=True)

    employee_id = updates.get("employee_id", assignment.employee_id)
    brand_id = updates.get("brand_id", assignment.brand_id)
    process_id = updates.get("process_id", assignment.process_id)

    if not db.query(Employee).filter(Employee.id == employee_id).first():
        raise HTTPException(status_code=404, detail="Employee not found")

    if not db.query(Brand).filter(Brand.id == brand_id).first():
        raise HTTPException(status_code=404, detail="Brand not found")

    if not db.query(Process).filter(Process.id == process_id).first():
        raise HTTPException(status_code=404, detail="Process not found")

    start_date = updates.get("start_date", assignment.start_date)
    end_date = updates.get("end_date", assignment.end_date)

    if start_date and end_date and end_date < start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date"
        )

    for key, value in updates.items():
        setattr(assignment, key, value)

    db.commit()
    db.refresh(assignment)

    return assignment


# DELETE ASSIGNMENT
@router.delete("/{assignment_id}")
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    db.delete(assignment)
    db.commit()

    return {"message": "Assignment deleted successfully"}

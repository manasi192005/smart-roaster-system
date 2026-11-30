
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Employee, EmployeeAvailability
from app.schemas.availability import (
    AvailabilityCreate,
    AvailabilityUpdate,
    AvailabilityResponse
)

router = APIRouter(
    prefix="/availability",
    tags=["Employee Availability"]
)


# CREATE AVAILABILITY
@router.post("/", response_model=AvailabilityResponse, status_code=201)
def create_availability(
    data: AvailabilityCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == data.employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    existing = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.employee_id == data.employee_id,
        EmployeeAvailability.date == data.date
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Availability already exists for this date"
        )

    record = EmployeeAvailability(**data.model_dump())

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# GET ALL AVAILABILITY RECORDS
@router.get("/", response_model=list[AvailabilityResponse])
def get_availability(db: Session = Depends(get_db)):
    return db.query(EmployeeAvailability).all()


# GET AVAILABILITY FOR ONE EMPLOYEE
@router.get("/employee/{employee_id}",
            response_model=list[AvailabilityResponse])
def get_employee_availability(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return db.query(EmployeeAvailability).filter(
        EmployeeAvailability.employee_id == employee_id
    ).all()


# UPDATE AVAILABILITY
@router.put("/{availability_id}", response_model=AvailabilityResponse)
def update_availability(
    availability_id: int,
    data: AvailabilityUpdate,
    db: Session = Depends(get_db)
):
    record = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.id == availability_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)

    return record


# DELETE AVAILABILITY
@router.delete("/{availability_id}")
def delete_availability(
    availability_id: int,
    db: Session = Depends(get_db)
):
    record = db.query(EmployeeAvailability).filter(
        EmployeeAvailability.id == availability_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    db.delete(record)
    db.commit()

    return {"message": "Availability deleted successfully"}

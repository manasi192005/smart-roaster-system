
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Employee, WeeklyOff
from app.schemas.weekly_off import (
    WeeklyOffCreate,
    WeeklyOffUpdate,
    WeeklyOffResponse
)

router = APIRouter(prefix="/weekly-offs", tags=["Weekly Offs"])


# CREATE WEEKLY OFF
@router.post("/", response_model=WeeklyOffResponse, status_code=201)
def create_weekly_off(
    data: WeeklyOffCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == data.employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    existing = db.query(WeeklyOff).filter(
        WeeklyOff.employee_id == data.employee_id,
        WeeklyOff.day_of_week == data.day_of_week
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Weekly off already exists for this employee"
        )

    weekly_off = WeeklyOff(**data.model_dump())

    db.add(weekly_off)
    db.commit()
    db.refresh(weekly_off)

    return weekly_off


# GET ALL WEEKLY OFFS
@router.get("/", response_model=list[WeeklyOffResponse])
def get_weekly_offs(db: Session = Depends(get_db)):
    return db.query(WeeklyOff).all()


# GET WEEKLY OFFS FOR AN EMPLOYEE
@router.get("/employee/{employee_id}",
            response_model=list[WeeklyOffResponse])
def get_employee_weekly_offs(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return db.query(WeeklyOff).filter(
        WeeklyOff.employee_id == employee_id
    ).all()


# UPDATE WEEKLY OFF
@router.put("/{weekly_off_id}", response_model=WeeklyOffResponse)
def update_weekly_off(
    weekly_off_id: int,
    data: WeeklyOffUpdate,
    db: Session = Depends(get_db)
):
    record = db.query(WeeklyOff).filter(
        WeeklyOff.id == weekly_off_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Weekly off not found")

    if data.day_of_week is not None:
        duplicate = db.query(WeeklyOff).filter(
            WeeklyOff.employee_id == record.employee_id,
            WeeklyOff.day_of_week == data.day_of_week,
            WeeklyOff.id != weekly_off_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="Weekly off already exists for this day"
            )

        record.day_of_week = data.day_of_week

    db.commit()
    db.refresh(record)

    return record


# DELETE WEEKLY OFF
@router.delete("/{weekly_off_id}")
def delete_weekly_off(
    weekly_off_id: int,
    db: Session = Depends(get_db)
):
    record = db.query(WeeklyOff).filter(
        WeeklyOff.id == weekly_off_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Weekly off not found")

    db.delete(record)
    db.commit()

    return {"message": "Weekly off deleted successfully"}

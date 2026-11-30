
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Employee, LeaveRequest
from app.schemas.leave import (
    LeaveCreate,
    LeaveUpdate,
    LeaveStatusUpdate,
    LeaveResponse
)

router = APIRouter(prefix="/leaves", tags=["Leave Management"])


# SUBMIT LEAVE REQUEST
@router.post("/", response_model=LeaveResponse, status_code=201)
def create_leave(data: LeaveCreate, db: Session = Depends(get_db)):

    employee = db.query(Employee).filter(
        Employee.id == data.employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if data.end_date < data.start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date"
        )

    leave = LeaveRequest(**data.model_dump(), status="pending")

    db.add(leave)
    db.commit()
    db.refresh(leave)

    return leave


# GET ALL LEAVE REQUESTS
@router.get("/", response_model=list[LeaveResponse])
def get_leaves(db: Session = Depends(get_db)):
    return db.query(LeaveRequest).all()


# GET LEAVES FOR ONE EMPLOYEE
@router.get("/employee/{employee_id}",
            response_model=list[LeaveResponse])
def get_employee_leaves(employee_id: int, db: Session = Depends(get_db)):

    return db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == employee_id
    ).all()


# UPDATE LEAVE DETAILS
@router.put("/{leave_id}", response_model=LeaveResponse)
def update_leave(
    leave_id: int,
    data: LeaveUpdate,
    db: Session = Depends(get_db)
):
    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    if leave.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending leave requests can be edited"
        )

    updates = data.model_dump(exclude_unset=True)

    start_date = updates.get("start_date", leave.start_date)
    end_date = updates.get("end_date", leave.end_date)

    if end_date < start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date"
        )

    for key, value in updates.items():
        setattr(leave, key, value)

    db.commit()
    db.refresh(leave)

    return leave


# APPROVE OR REJECT LEAVE
@router.patch("/{leave_id}/status", response_model=LeaveResponse)
def update_leave_status(
    leave_id: int,
    data: LeaveStatusUpdate,
    db: Session = Depends(get_db)
):
    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    if data.status not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be approved or rejected"
        )

    if leave.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending leave requests can be reviewed"
        )

    leave.status = data.status

    db.commit()
    db.refresh(leave)

    return leave


# DELETE LEAVE REQUEST
@router.delete("/{leave_id}")
def delete_leave(leave_id: int, db: Session = Depends(get_db)):

    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    if leave.status == "approved":
        raise HTTPException(
            status_code=400,
            detail="Approved leave cannot be deleted"
        )

    db.delete(leave)
    db.commit()

    return {"message": "Leave request deleted successfully"}

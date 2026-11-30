
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Process
from app.schemas.process import (
    ProcessCreate,
    ProcessUpdate,
    ProcessResponse
)

router = APIRouter(prefix="/processes", tags=["Processes"])


# CREATE
@router.post("/", response_model=ProcessResponse, status_code=201)
def create_process(data: ProcessCreate, db: Session = Depends(get_db)):

    existing = db.query(Process).filter(
        Process.name == data.name
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Process already exists")

    process = Process(**data.model_dump())

    db.add(process)
    db.commit()
    db.refresh(process)

    return process


# READ ALL
@router.get("/", response_model=list[ProcessResponse])
def get_processes(db: Session = Depends(get_db)):
    return db.query(Process).all()


# READ ONE
@router.get("/{process_id}", response_model=ProcessResponse)
def get_process(process_id: int, db: Session = Depends(get_db)):

    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    return process


# UPDATE
@router.put("/{process_id}", response_model=ProcessResponse)
def update_process(
    process_id: int,
    data: ProcessUpdate,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(process, key, value)

    db.commit()
    db.refresh(process)

    return process


# DELETE
@router.delete("/{process_id}")
def delete_process(process_id: int, db: Session = Depends(get_db)):

    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if not process:
        raise HTTPException(status_code=404, detail="Process not found")

    db.delete(process)
    db.commit()

    return {"message": "Process deleted successfully"}

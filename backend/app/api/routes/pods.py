
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Pod, Employee
from app.schemas.pod import PodCreate, PodUpdate, PodResponse

router = APIRouter(prefix="/pods", tags=["Pods"])


# CREATE POD
@router.post("/", response_model=PodResponse, status_code=201)
def create_pod(data: PodCreate, db: Session = Depends(get_db)):

    existing = db.query(Pod).filter(Pod.name == data.name).first()

    if existing:
        raise HTTPException(status_code=409, detail="Pod already exists")

    if data.lead_employee_id is not None:
        lead = db.query(Employee).filter(
            Employee.id == data.lead_employee_id
        ).first()

        if not lead:
            raise HTTPException(status_code=404, detail="Pod lead not found")

    pod = Pod(**data.model_dump())
    db.add(pod)
    db.commit()
    db.refresh(pod)

    return pod


# GET ALL PODS
@router.get("/", response_model=list[PodResponse])
def get_pods(db: Session = Depends(get_db)):
    return db.query(Pod).all()


# GET POD BY ID
@router.get("/{pod_id}", response_model=PodResponse)
def get_pod(pod_id: int, db: Session = Depends(get_db)):

    pod = db.query(Pod).filter(Pod.id == pod_id).first()

    if not pod:
        raise HTTPException(status_code=404, detail="Pod not found")

    return pod


# UPDATE POD
@router.put("/{pod_id}", response_model=PodResponse)
def update_pod(
    pod_id: int,
    data: PodUpdate,
    db: Session = Depends(get_db)
):
    pod = db.query(Pod).filter(Pod.id == pod_id).first()

    if not pod:
        raise HTTPException(status_code=404, detail="Pod not found")

    updates = data.model_dump(exclude_unset=True)

    if "lead_employee_id" in updates and updates["lead_employee_id"] is not None:
        lead = db.query(Employee).filter(
            Employee.id == updates["lead_employee_id"]
        ).first()

        if not lead:
            raise HTTPException(status_code=404, detail="Pod lead not found")

    for key, value in updates.items():
        setattr(pod, key, value)

    db.commit()
    db.refresh(pod)

    return pod


# DELETE POD
@router.delete("/{pod_id}")
def delete_pod(pod_id: int, db: Session = Depends(get_db)):

    pod = db.query(Pod).filter(Pod.id == pod_id).first()

    if not pod:
        raise HTTPException(status_code=404, detail="Pod not found")

    # Prevent deleting a pod that still has employees
    members = db.query(Employee).filter(
        Employee.pod_id == pod_id
    ).first()

    if members:
        raise HTTPException(
            status_code=409,
            detail="Move pod members to another pod before deleting"
        )

    db.delete(pod)
    db.commit()

    return {"message": "Pod deleted successfully"}

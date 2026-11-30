from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db, models, schemas

router = APIRouter(prefix="/api", tags=["CRUD"])

# ---------- Employee CRUD ----------
@router.get("/employees", response_model=list[schemas.employee.EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    return db.query(models.Employee).all()

@router.post("/employees", response_model=schemas.employee.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(emp: schemas.employee.EmployeeCreate, db: Session = Depends(get_db)):
    db_emp = models.Employee(**emp.dict())
    db.add(db_emp)
    db.commit()
    db.refresh(db_emp)
    return db_emp

@router.patch("/employees/{emp_id}", response_model=schemas.employee.EmployeeResponse)
def update_employee(emp_id: int, emp: schemas.employee.EmployeeUpdate, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == emp_id).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    for field, value in emp.dict(exclude_unset=True).items():
        setattr(db_emp, field, value)
    db.commit()
    db.refresh(db_emp)
    return db_emp

@router.delete("/employees/{emp_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == emp_id).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.delete(db_emp)
    db.commit()
    return

# Similar CRUD endpoints can be added for Pods, Brands, Processes, Rules, Holidays, Leaves.
# For brevity we expose only Employee here; other models follow the same pattern.

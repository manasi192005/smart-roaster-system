from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from app.db.database import get_db
from app.services.validation_service import ValidationService

router = APIRouter(prefix="/validation", tags=["Validation"])

@router.get("/", summary="Run full data validation")
def run_validation(db: Session = Depends(get_db)):
    service = ValidationService(db)
    errors = service.validate_all()
    if not errors:
        return {"status": "ok", "message": "No validation errors"}
    return {"status": "issues", "errors": errors}

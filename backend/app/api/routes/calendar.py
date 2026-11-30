from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from app.db.database import get_db
from app.db import models
from app.schemas.operating_calendar import (
    OperatingCalendarCreate,
    OperatingCalendarUpdate,
    OperatingCalendarResponse,
)
from app.schemas.public_holiday import (
    PublicHolidayCreate,
    PublicHolidayUpdate,
    PublicHolidayResponse,
)
from app.schemas.calendar_override import (
    CalendarOverrideCreate,
    CalendarOverrideUpdate,
    CalendarOverrideResponse,
)
from app.services.calendar_service import CalendarService

router = APIRouter(prefix="/calendar", tags=["Calendar Management"])

# ---------- Operating Calendar CRUD ----------
@router.post("/operating", response_model=OperatingCalendarResponse, status_code=201)
def create_operating_calendar(
    data: OperatingCalendarCreate, db: Session = Depends(get_db)
):
    rule = models.OperatingCalendar(**data.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule

@router.get("/operating", response_model=list[OperatingCalendarResponse])
def list_operating_calendars(
    brand_id: int | None = Query(None), process_id: int | None = Query(None), db: Session = Depends(get_db)
):
    q = db.query(models.OperatingCalendar)
    if brand_id is not None:
        q = q.filter(models.OperatingCalendar.brand_id == brand_id)
    if process_id is not None:
        q = q.filter(models.OperatingCalendar.process_id == process_id)
    return q.all()

@router.put("/operating/{rule_id}", response_model=OperatingCalendarResponse)
def update_operating_calendar(
    rule_id: int,
    data: OperatingCalendarUpdate,
    db: Session = Depends(get_db),
):
    rule = db.query(models.OperatingCalendar).filter(models.OperatingCalendar.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Operating rule not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(rule, key, value)
    db.commit()
    db.refresh(rule)
    return rule

@router.delete("/operating/{rule_id}")
def delete_operating_calendar(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(models.OperatingCalendar).filter(models.OperatingCalendar.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Operating rule not found")
    db.delete(rule)
    db.commit()
    return {"message": "Operating rule deleted"}

# ---------- Public Holiday CRUD ----------
@router.post("/holiday", response_model=PublicHolidayResponse, status_code=201)
def create_holiday(data: PublicHolidayCreate, db: Session = Depends(get_db)):
    holiday = models.PublicHoliday(**data.model_dump())
    db.add(holiday)
    db.commit()
    db.refresh(holiday)
    return holiday

@router.get("/holiday", response_model=list[PublicHolidayResponse])
def list_holidays(
    brand_id: int | None = Query(None), process_id: int | None = Query(None), db: Session = Depends(get_db)
):
    q = db.query(models.PublicHoliday)
    if brand_id is not None:
        q = q.filter(models.PublicHoliday.brand_id == brand_id)
    if process_id is not None:
        q = q.filter(models.PublicHoliday.process_id == process_id)
    return q.all()

@router.put("/holiday/{holiday_id}", response_model=PublicHolidayResponse)
def update_holiday(
    holiday_id: int,
    data: PublicHolidayUpdate,
    db: Session = Depends(get_db),
):
    holiday = db.query(models.PublicHoliday).filter(models.PublicHoliday.id == holiday_id).first()
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(holiday, key, value)
    db.commit()
    db.refresh(holiday)
    return holiday

@router.delete("/holiday/{holiday_id}")
def delete_holiday(holiday_id: int, db: Session = Depends(get_db)):
    holiday = db.query(models.PublicHoliday).filter(models.PublicHoliday.id == holiday_id).first()
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    db.delete(holiday)
    db.commit()
    return {"message": "Holiday deleted"}

# ---------- Calendar Override CRUD ----------
@router.post("/override", response_model=CalendarOverrideResponse, status_code=201)
def create_override(data: CalendarOverrideCreate, db: Session = Depends(get_db)):
    ov = models.CalendarOverride(**data.model_dump())
    db.add(ov)
    db.commit()
    db.refresh(ov)
    return ov

@router.get("/override", response_model=list[CalendarOverrideResponse])
def list_overrides(
    brand_id: int | None = Query(None), process_id: int | None = Query(None), db: Session = Depends(get_db)
):
    q = db.query(models.CalendarOverride)
    if brand_id is not None:
        q = q.filter(models.CalendarOverride.brand_id == brand_id)
    if process_id is not None:
        q = q.filter(models.CalendarOverride.process_id == process_id)
    return q.all()

@router.put("/override/{override_id}", response_model=CalendarOverrideResponse)
def update_override(
    override_id: int,
    data: CalendarOverrideUpdate,
    db: Session = Depends(get_db),
):
    ov = db.query(models.CalendarOverride).filter(models.CalendarOverride.id == override_id).first()
    if not ov:
        raise HTTPException(status_code=404, detail="Override not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ov, key, value)
    db.commit()
    db.refresh(ov)
    return ov

@router.delete("/override/{override_id}")
def delete_override(override_id: int, db: Session = Depends(get_db)):
    ov = db.query(models.CalendarOverride).filter(models.CalendarOverride.id == override_id).first()
    if not ov:
        raise HTTPException(status_code=404, detail="Override not found")
    db.delete(ov)
    db.commit()
    return {"message": "Override deleted"}

# ---------- Utility endpoints ----------
@router.get("/is_working_day")
def api_is_working_day(
    brand_id: int,
    process_id: int,
    target_date: date = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    service = CalendarService(db)
    return {"is_working_day": service.is_working_day(brand_id, process_id, target_date)}

@router.get("/minimum_staffing")
def api_minimum_staffing(
    brand_id: int,
    process_id: int,
    target_date: date = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    service = CalendarService(db)
    return {"minimum_staffing": service.minimum_staffing(brand_id, process_id, target_date)}

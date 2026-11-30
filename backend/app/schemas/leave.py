
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class LeaveCreate(BaseModel):
    employee_id: int
    start_date: date
    end_date: date
    reason: Optional[str] = None


class LeaveUpdate(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    reason: Optional[str] = None


class LeaveStatusUpdate(BaseModel):
    status: str


class LeaveResponse(BaseModel):
    id: int
    employee_id: int
    start_date: date
    end_date: date
    reason: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)

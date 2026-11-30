
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class AssignmentCreate(BaseModel):
    employee_id: int
    brand_id: int
    process_id: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_primary: bool = False


class AssignmentUpdate(BaseModel):
    employee_id: Optional[int] = None
    brand_id: Optional[int] = None
    process_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_primary: Optional[bool] = None


class AssignmentResponse(BaseModel):
    id: int
    employee_id: int
    brand_id: int
    process_id: int
    start_date: Optional[date]
    end_date: Optional[date]
    is_primary: bool

    model_config = ConfigDict(from_attributes=True)

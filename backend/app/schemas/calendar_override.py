from pydantic import BaseModel, ConfigDict, Field
from datetime import date
from typing import Optional

class CalendarOverrideCreate(BaseModel):
    brand_id: int
    process_id: int
    override_date: date
    is_working_day: bool = True
    minimum_staffing: int = 1
    reason: Optional[str] = None

class CalendarOverrideUpdate(BaseModel):
    is_working_day: Optional[bool] = None
    minimum_staffing: Optional[int] = None
    reason: Optional[str] = None

class CalendarOverrideResponse(BaseModel):
    id: int
    brand_id: int
    process_id: int
    override_date: date
    is_working_day: bool
    minimum_staffing: int
    reason: Optional[str]

    model_config = ConfigDict(from_attributes=True)

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import date

class OperatingCalendarCreate(BaseModel):
    brand_id: int
    process_id: int
    day_of_week: int = Field(..., ge=0, le=6, description="Monday=0, Sunday=6")
    is_working_day: bool = True
    minimum_staffing: int = 1

class OperatingCalendarUpdate(BaseModel):
    day_of_week: Optional[int] = Field(default=None, ge=0, le=6)
    is_working_day: Optional[bool] = None
    minimum_staffing: Optional[int] = None

class OperatingCalendarResponse(BaseModel):
    id: int
    brand_id: int
    process_id: int
    day_of_week: int
    is_working_day: bool
    minimum_staffing: int

    model_config = ConfigDict(from_attributes=True)

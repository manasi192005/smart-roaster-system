from pydantic import BaseModel, ConfigDict, Field
from datetime import date
from typing import Optional

class PublicHolidayCreate(BaseModel):
    holiday_date: date
    name: str
    brand_id: Optional[int] = None
    process_id: Optional[int] = None

class PublicHolidayUpdate(BaseModel):
    holiday_date: Optional[date] = None
    name: Optional[str] = None
    brand_id: Optional[int] = None
    process_id: Optional[int] = None

class PublicHolidayResponse(BaseModel):
    id: int
    holiday_date: date
    name: str
    brand_id: Optional[int]
    process_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)

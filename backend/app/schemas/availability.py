
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class AvailabilityCreate(BaseModel):
    employee_id: int
    date: date
    is_available: bool = True
    preferred_off: bool = False


class AvailabilityUpdate(BaseModel):
    is_available: Optional[bool] = None
    preferred_off: Optional[bool] = None


class AvailabilityResponse(BaseModel):
    id: int
    employee_id: int
    date: date
    is_available: bool
    preferred_off: bool

    model_config = ConfigDict(from_attributes=True)

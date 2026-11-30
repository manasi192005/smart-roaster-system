
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class WeeklyOffCreate(BaseModel):
    employee_id: int
    day_of_week: int = Field(ge=0, le=6)


class WeeklyOffUpdate(BaseModel):
    day_of_week: Optional[int] = Field(default=None, ge=0, le=6)


class WeeklyOffResponse(BaseModel):
    id: int
    employee_id: int
    day_of_week: int

    model_config = ConfigDict(from_attributes=True)


from pydantic import BaseModel, ConfigDict
from typing import Optional


class PodCreate(BaseModel):
    name: str
    lead_employee_id: Optional[int] = None


class PodUpdate(BaseModel):
    name: Optional[str] = None
    lead_employee_id: Optional[int] = None


class PodResponse(BaseModel):
    id: int
    name: str
    lead_employee_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)

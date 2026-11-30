
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional


class EmployeeCreate(BaseModel):
    employee_code: str
    full_name: str
    email: EmailStr
    pod_id: Optional[int] = None


class EmployeeUpdate(BaseModel):
    employee_code: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    pod_id: Optional[int] = None
    is_active: Optional[bool] = None


class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    full_name: str
    email: EmailStr
    pod_id: Optional[int]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

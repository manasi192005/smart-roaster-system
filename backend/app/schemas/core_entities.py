from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional

# ---- Pod ----
class PodCreate(BaseModel):
    name: str

class PodUpdate(BaseModel):
    name: Optional[str] = None

class PodResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)

# ---- Brand ----
class BrandCreate(BaseModel):
    name: str
    description: Optional[str] = None

class BrandUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class BrandResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# ---- Process ----
class ProcessCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProcessUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class ProcessResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# ---- Rule ----
class RuleCreate(BaseModel):
    brand_id: int
    process_id: int
    coverage_required: int
    calendar_type: str  # e.g. "365", "working_except_holidays", "weekends_off"
    weekly_off_day: Optional[int] = None  # 0‑6 where 0=Monday

class RuleUpdate(BaseModel):
    coverage_required: Optional[int] = None
    calendar_type: Optional[str] = None
    weekly_off_day: Optional[int] = None

class RuleResponse(BaseModel):
    id: int
    brand_id: int
    process_id: int
    coverage_required: int
    calendar_type: str
    weekly_off_day: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

# ---- Holiday ----
class HolidayCreate(BaseModel):
    date: str  # YYYY‑MM‑DD
    name: str

class HolidayUpdate(BaseModel):
    date: Optional[str] = None
    name: Optional[str] = None

class HolidayResponse(BaseModel):
    id: int
    date: str
    name: str

    model_config = ConfigDict(from_attributes=True)

# ---- Leave ----
class LeaveCreate(BaseModel):
    employee_id: int
    start_date: str
    end_date: str
    reason: Optional[str] = None

class LeaveUpdate(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    reason: Optional[str] = None

class LeaveResponse(BaseModel):
    id: int
    employee_id: int
    start_date: str
    end_date: str
    reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

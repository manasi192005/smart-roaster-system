from datetime import date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class RosterGenerateRequest(BaseModel):
    start_date: date = Field(..., description="Planning horizon start date")
    end_date: date = Field(..., description="Planning horizon end date")


class AssignmentResponse(BaseModel):
    id: int
    employee_id: int
    brand_id: int
    process_id: int
    start_date: date
    end_date: date
    is_primary: bool

    class Config:
        from_attributes = True


class ConflictItem(BaseModel):
    type: str
    severity: str
    brand_id: int
    brand_name: str
    process_id: int
    process_name: str
    date: str
    required_staff: int
    assigned_staff: int
    shortfall: int
    message: str
    suggested_action: str


class CoverageStats(BaseModel):
    total_slots_needed: int
    total_slots_filled: int
    coverage_percentage: float
    gap_count: int


class RosterGenerateResponse(BaseModel):
    assignments: List[AssignmentResponse]
    warnings: List[str] = []
    conflicts: List[ConflictItem] = []
    stats: Optional[CoverageStats] = None


class SimulateChangeRequest(BaseModel):
    employee_id: int
    date: date
    change_type: str = "leave"
    reason: Optional[str] = "Personal emergency"


class SimulateChangeResponse(BaseModel):
    employee_id: int
    employee_name: str
    date: str
    change_type: str
    severity: str
    affected_brand: Optional[str] = None
    affected_process: Optional[str] = None
    is_single_resource_brand: bool
    analysis: str
    remaining_brand_staff_count: int
    available_pod_backups: List[Dict[str, Any]] = []
    recommended_action: str

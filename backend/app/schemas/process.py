
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ProcessCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProcessUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProcessResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]

    model_config = ConfigDict(from_attributes=True)


from pydantic import BaseModel, ConfigDict
from typing import Optional


class BrandCreate(BaseModel):
    name: str
    description: Optional[str] = None


class BrandUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class BrandResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

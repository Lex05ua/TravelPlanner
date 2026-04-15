from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field, validator

class PlaceBase(BaseModel):
    external_id: int = Field(..., description="Art Institute of Chicago artwork ID")
    notes: Optional[str] = None
class PlaceCreate(PlaceBase):
    pass

class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    visited: Optional[bool] = None

    @validator("notes", "visited", pre=True, always=True)
    def passthrough(cls, v):
        return v


class PlaceInProject(PlaceBase):
    id: int
    visited: bool

    class Config:
        orm_mode = True


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectCreate(ProjectBase):
    places: List[PlaceCreate] = Field(
        ..., description="List of places to create with project (min 1, max 10)"
    )

    @validator("places")
    def validate_places_len(cls, v):
        if not v or len(v) == 0:
            raise ValueError("Project must contain at least 1 place")
        if len(v) > 10:
            raise ValueError("Project cannot have more than 10 places")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectOut(ProjectBase):
    id: int
    is_completed: bool
    places: List[PlaceInProject] = []

    class Config:
        orm_mode = True

from typing import Literal
from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, examples=["payment-gateway"])
    owner_team: str = Field(..., min_length=2, max_length=50, examples=["Checkout Team"])


class ServiceResponse(BaseModel):
    id: int
    name: str
    owner_team: str
    created_at: str


SeverityLevel = Literal["P1", "P2", "P3"]
IncidentStatus = Literal["open", "acknowledged", "resolved"]


class IncidentCreate(BaseModel):
    service_id: int = Field(..., gt=0, examples=[1])
    title: str = Field(..., min_length=3, max_length=120, examples=["500 errors on /checkout"])
    severity: SeverityLevel = Field(..., examples=["P1"])


class IncidentResponse(BaseModel):
    id: int
    service_id: int
    title: str
    severity: SeverityLevel
    status: IncidentStatus
    created_at: str
    resolved_at: str | None = None
from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, examples=["payment-gateway"])
    owner_team: str = Field(..., min_length=2, max_length=50, examples=["Checkout Team"])


class ServiceResponse(BaseModel):
    id: int
    name: str
    owner_team: str
    created_at: str
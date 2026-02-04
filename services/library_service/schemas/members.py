from datetime import datetime
from pydantic import BaseModel, Field


class MemberCreate(BaseModel):
    full_name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)


class MemberUpdate(BaseModel):
    full_name: str | None = Field(None, min_length=1)
    email: str | None = Field(None, min_length=1)


class MemberOut(BaseModel):
    id: int
    full_name: str
    email: str
    created_at: datetime | None

    model_config = {"from_attributes": True}

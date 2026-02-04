from datetime import datetime
from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    isbn: str = Field(..., min_length=1)
    total_copies: int = Field(default=1, ge=0)
    available_copies: int | None = None  # if omitted, set to total_copies in service


class BookUpdate(BaseModel):
    title: str | None = Field(None, min_length=1)
    author: str | None = Field(None, min_length=1)
    isbn: str | None = Field(None, min_length=1)
    total_copies: int | None = Field(None, ge=0)
    available_copies: int | None = Field(None, ge=0)


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    total_copies: int
    available_copies: int
    created_at: datetime | None

    model_config = {"from_attributes": True}

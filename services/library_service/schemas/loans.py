from datetime import datetime
from pydantic import BaseModel, Field


class LoanBorrowRequest(BaseModel):
    member_id: int = Field(..., gt=0)
    book_id: int = Field(..., gt=0)


class LoanReturnRequest(BaseModel):
    loan_id: int = Field(..., gt=0)


class LoanOut(BaseModel):
    id: int
    member_id: int
    book_id: int
    borrowed_at: datetime | None
    due_date: datetime | None
    returned_at: datetime | None

    model_config = {"from_attributes": True}

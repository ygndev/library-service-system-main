from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.loans import LoanBorrowRequest, LoanReturnRequest, LoanOut
from services.loan_service import LoanService

router = APIRouter()


@router.post("/borrow", response_model=LoanOut)
def borrow(body: LoanBorrowRequest, db: Session = Depends(get_db)):
    service = LoanService(db)
    loan, err = service.borrow(member_id=body.member_id, book_id=body.book_id)
    if err:
        if "not found" in err.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)
    return loan


@router.post("/return", response_model=LoanOut)
def return_loan(body: LoanReturnRequest, db: Session = Depends(get_db)):
    service = LoanService(db)
    loan, err = service.return_loan(loan_id=body.loan_id)
    if err:
        if "not found" in err.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)
    return loan


@router.get("", response_model=list[LoanOut])
def list_loans(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = LoanService(db)
    return service.list_loans(skip=skip, limit=limit)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.members import MemberCreate, MemberUpdate, MemberOut
from schemas.loans import LoanOut
from services.member_service import MemberService
from services.loan_service import LoanService

router = APIRouter()


@router.post("", response_model=MemberOut, status_code=status.HTTP_201_CREATED)
def create_member(body: MemberCreate, db: Session = Depends(get_db)):
    service = MemberService(db)
    member, err = service.create(body)
    if err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)
    return member


@router.get("", response_model=list[MemberOut])
def list_members(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = MemberService(db)
    return service.list_members(skip=skip, limit=limit)


@router.get("/{member_id}/loans", response_model=list[LoanOut])
def list_member_loans(member_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = LoanService(db)
    return service.list_loans_by_member(member_id, skip=skip, limit=limit)


@router.get("/{member_id}", response_model=MemberOut)
def get_member(member_id: int, db: Session = Depends(get_db)):
    service = MemberService(db)
    member = service.get_by_id(member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
    return member


@router.put("/{member_id}", response_model=MemberOut)
def update_member(member_id: int, body: MemberUpdate, db: Session = Depends(get_db)):
    service = MemberService(db)
    member, err = service.update(member_id, body)
    if err:
        if "not found" in err.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)
    return member


@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    service = MemberService(db)
    if not service.delete(member_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")

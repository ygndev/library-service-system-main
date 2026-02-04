from datetime import datetime
from sqlalchemy.orm import Session
from models.loan import Loan


class LoanRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        member_id: int,
        book_id: int,
        borrowed_at: datetime,
        due_date: datetime,
    ) -> Loan:
        loan = Loan(
            member_id=member_id,
            book_id=book_id,
            borrowed_at=borrowed_at,
            due_date=due_date,
        )
        self.db.add(loan)
        self.db.commit()
        self.db.refresh(loan)
        return loan

    def get_by_id(self, loan_id: int) -> Loan | None:
        return self.db.query(Loan).filter(Loan.id == loan_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Loan]:
        return self.db.query(Loan).offset(skip).limit(limit).all()

    def get_by_member(self, member_id: int, skip: int = 0, limit: int = 100) -> list[Loan]:
        return (
            self.db.query(Loan)
            .filter(Loan.member_id == member_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def set_returned(self, loan: Loan, returned_at: datetime) -> Loan:
        loan.returned_at = returned_at
        self.db.commit()
        self.db.refresh(loan)
        return loan

from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from models.loan import Loan
from repositories.loan_repository import LoanRepository
from repositories.member_repository import MemberRepository
from repositories.book_repository import BookRepository


class LoanService:
    def __init__(self, db: Session):
        self.db = db
        self.loan_repo = LoanRepository(db)
        self.member_repo = MemberRepository(db)
        self.book_repo = BookRepository(db)

    def borrow(self, member_id: int, book_id: int) -> tuple[Loan | None, str | None]:
        """Returns (loan, None) on success or (None, error_detail). Transactional."""
        member = self.member_repo.get_by_id(member_id)
        if not member:
            return None, "Member not found"
        book = self.book_repo.get_by_id(book_id)
        if not book:
            return None, "Book not found"
        if book.available_copies <= 0:
            return None, "No copies available"
        try:
            now = datetime.now(timezone.utc)
            due_date = now + timedelta(days=14)
            loan = Loan(
                member_id=member_id,
                book_id=book_id,
                borrowed_at=now,
                due_date=due_date,
            )
            self.db.add(loan)
            self.db.flush()
            book.available_copies -= 1
            self.db.commit()
            self.db.refresh(loan)
            return loan, None
        except Exception:
            self.db.rollback()
            raise

    def return_loan(self, loan_id: int) -> tuple[Loan | None, str | None]:
        """Returns (loan, None) on success or (None, error_detail). Transactional."""
        loan = self.loan_repo.get_by_id(loan_id)
        if not loan:
            return None, "Loan not found"
        if loan.returned_at is not None:
            return None, "Loan already returned"
        book = self.book_repo.get_by_id(loan.book_id)
        if not book:
            return None, "Book not found"
        try:
            now = datetime.now(timezone.utc)
            loan.returned_at = now
            book.available_copies += 1
            self.db.commit()
            self.db.refresh(loan)
            return loan, None
        except Exception:
            self.db.rollback()
            raise

    def list_loans(self, skip: int = 0, limit: int = 100) -> list[Loan]:
        return self.loan_repo.get_all(skip=skip, limit=limit)

    def list_loans_by_member(self, member_id: int, skip: int = 0, limit: int = 100) -> list[Loan]:
        return self.loan_repo.get_by_member(member_id, skip=skip, limit=limit)

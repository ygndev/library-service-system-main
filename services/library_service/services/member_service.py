from sqlalchemy.orm import Session
from repositories.member_repository import MemberRepository
from models.member import Member
from schemas.members import MemberCreate, MemberUpdate


class MemberService:
    def __init__(self, db: Session):
        self.repo = MemberRepository(db)

    def create(self, data: MemberCreate) -> tuple[Member | None, str | None]:
        """Returns (member, None) on success or (None, error_detail) for duplicate."""
        if self.repo.get_by_email(data.email):
            return None, "Member with this email already exists"
        member = self.repo.create(full_name=data.full_name, email=data.email)
        return member, None

    def get_by_id(self, member_id: int) -> Member | None:
        return self.repo.get_by_id(member_id)

    def list_members(self, skip: int = 0, limit: int = 100) -> list[Member]:
        return self.repo.get_all(skip=skip, limit=limit)

    def update(self, member_id: int, data: MemberUpdate) -> tuple[Member | None, str | None]:
        """Returns (member, None) on success or (None, error_detail) for 404/duplicate."""
        member = self.repo.get_by_id(member_id)
        if not member:
            return None, "Member not found"
        if data.email is not None and data.email != member.email:
            if self.repo.get_by_email(data.email):
                return None, "Member with this email already exists"
        updated = self.repo.update(
            member_id,
            full_name=data.full_name,
            email=data.email,
        )
        return updated, None

    def delete(self, member_id: int) -> bool:
        return self.repo.delete(member_id)

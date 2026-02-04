from sqlalchemy.orm import Session
from models.member import Member


class MemberRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, member_id: int) -> Member | None:
        return self.db.query(Member).filter(Member.id == member_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Member]:
        return self.db.query(Member).offset(skip).limit(limit).all()

    def get_by_email(self, email: str) -> Member | None:
        return self.db.query(Member).filter(Member.email == email).first()

    def create(self, full_name: str, email: str) -> Member:
        member = Member(full_name=full_name, email=email)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def update(
        self,
        member_id: int,
        *,
        full_name: str | None = None,
        email: str | None = None,
    ) -> Member | None:
        member = self.get_by_id(member_id)
        if not member:
            return None
        if full_name is not None:
            member.full_name = full_name
        if email is not None:
            member.email = email
        self.db.commit()
        self.db.refresh(member)
        return member

    def delete(self, member_id: int) -> bool:
        member = self.get_by_id(member_id)
        if not member:
            return False
        self.db.delete(member)
        self.db.commit()
        return True

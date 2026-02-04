from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from core.security import get_password_hash, verify_password, create_access_token


class AuthBusinessService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def register(self, email: str, password: str):
        if self.user_repo.get_by_email(email):
            return None
        hashed = get_password_hash(password)
        return self.user_repo.create(email, hashed)

    def authenticate(self, email: str, password: str) -> str | None:
        user = self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return create_access_token(data={"sub": str(user.id), "email": user.email})

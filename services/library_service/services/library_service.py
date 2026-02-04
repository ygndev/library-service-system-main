from sqlalchemy.orm import Session
from repositories.book_repository import BookRepository
from models.book import Book


class LibraryBusinessService:
    def __init__(self, db: Session):
        self.book_repo = BookRepository(db)

    def get_book(self, book_id: int) -> Book | None:
        return self.book_repo.get_by_id(book_id)

    def list_books(self, skip: int = 0, limit: int = 100):
        return self.book_repo.get_all(skip=skip, limit=limit)

    def add_book(self, title: str, author: str, isbn: str | None = None) -> Book | None:
        if isbn and self.book_repo.get_by_isbn(isbn):
            return None
        return self.book_repo.create(title=title, author=author, isbn=isbn)

    def checkout_book(self, book_id: int) -> Book | None:
        book = self.book_repo.get_by_id(book_id)
        if not book or not book.available:
            return None
        return self.book_repo.update_availability(book_id, available=False)

    def return_book(self, book_id: int) -> Book | None:
        book = self.book_repo.get_by_id(book_id)
        if not book:
            return None
        return self.book_repo.update_availability(book_id, available=True)

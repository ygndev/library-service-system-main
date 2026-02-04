from sqlalchemy.orm import Session
from models.book import Book


class BookRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, book_id: int) -> Book | None:
        return self.db.query(Book).filter(Book.id == book_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Book]:
        return self.db.query(Book).offset(skip).limit(limit).all()

    def get_by_isbn(self, isbn: str) -> Book | None:
        return self.db.query(Book).filter(Book.isbn == isbn).first()

    def create(
        self,
        title: str,
        author: str,
        isbn: str,
        total_copies: int = 1,
        available_copies: int | None = None,
    ) -> Book:
        if available_copies is None:
            available_copies = total_copies
        book = Book(
            title=title,
            author=author,
            isbn=isbn,
            total_copies=total_copies,
            available_copies=available_copies,
        )
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        return book

    def update(
        self,
        book_id: int,
        *,
        title: str | None = None,
        author: str | None = None,
        isbn: str | None = None,
        total_copies: int | None = None,
        available_copies: int | None = None,
    ) -> Book | None:
        book = self.get_by_id(book_id)
        if not book:
            return None
        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        if isbn is not None:
            book.isbn = isbn
        if total_copies is not None:
            book.total_copies = total_copies
        if available_copies is not None:
            book.available_copies = available_copies
        self.db.commit()
        self.db.refresh(book)
        return book

    def delete(self, book_id: int) -> bool:
        book = self.get_by_id(book_id)
        if not book:
            return False
        self.db.delete(book)
        self.db.commit()
        return True

from sqlalchemy.orm import Session
from repositories.book_repository import BookRepository
from models.book import Book
from schemas.books import BookCreate, BookUpdate


class BookService:
    def __init__(self, db: Session):
        self.repo = BookRepository(db)

    def create(self, data: BookCreate) -> tuple[Book | None, str | None]:
        """Returns (book, None) on success or (None, error_detail) on validation/duplicate."""
        if data.total_copies < 0:
            return None, "total_copies cannot be negative"
        available = data.available_copies if data.available_copies is not None else data.total_copies
        if available < 0:
            return None, "available_copies cannot be negative"
        if available > data.total_copies:
            return None, "available_copies cannot exceed total_copies"
        if self.repo.get_by_isbn(data.isbn):
            return None, "Book with this ISBN already exists"
        book = self.repo.create(
            title=data.title,
            author=data.author,
            isbn=data.isbn,
            total_copies=data.total_copies,
            available_copies=available,
        )
        return book, None

    def get_by_id(self, book_id: int) -> Book | None:
        return self.repo.get_by_id(book_id)

    def list_books(self, skip: int = 0, limit: int = 100) -> list[Book]:
        return self.repo.get_all(skip=skip, limit=limit)

    def update(self, book_id: int, data: BookUpdate) -> tuple[Book | None, str | None]:
        """Returns (book, None) on success or (None, error_detail) for 404/400."""
        book = self.repo.get_by_id(book_id)
        if not book:
            return None, "Book not found"
        total = data.total_copies if data.total_copies is not None else book.total_copies
        available = data.available_copies if data.available_copies is not None else book.available_copies
        if total < 0:
            return None, "total_copies cannot be negative"
        if available < 0:
            return None, "available_copies cannot be negative"
        if available > total:
            return None, "available_copies cannot exceed total_copies"
        if data.isbn is not None and data.isbn != book.isbn:
            if self.repo.get_by_isbn(data.isbn):
                return None, "Book with this ISBN already exists"
        updated = self.repo.update(
            book_id,
            title=data.title,
            author=data.author,
            isbn=data.isbn,
            total_copies=data.total_copies,
            available_copies=data.available_copies,
        )
        return updated, None

    def delete(self, book_id: int) -> bool:
        return self.repo.delete(book_id)

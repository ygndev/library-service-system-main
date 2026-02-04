# Library Service

REST API for library catalog, members, and loans. Built with FastAPI and layered architecture.

## Run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

## Run tests

```bash
python -m pytest tests/ -v
```

## Endpoints

### Health

- **GET /health** — Service health check.

### Books

- **POST /books** — Create a book (title, author, isbn, total_copies, optional available_copies).
- **GET /books** — List books (optional skip, limit).
- **GET /books/{id}** — Get a book by id.
- **PUT /books/{id}** — Update a book.
- **DELETE /books/{id}** — Delete a book.

### Members

- **POST /members** — Create a member (full_name, email).
- **GET /members** — List members (optional skip, limit).
- **GET /members/{id}** — Get a member by id.
- **GET /members/{id}/loans** — List loans for that member only.
- **PUT /members/{id}** — Update a member.
- **DELETE /members/{id}** — Delete a member.

### Loans (borrow / return)

- **POST /loans/borrow** — Borrow a book. Body: `{ "member_id", "book_id" }`.  
  Member and book must exist; book must have `available_copies > 0`. Creates a loan with `due_date = borrowed_at + 14 days` and decrements the book’s `available_copies` by 1. Returns 400 if no copies available, 404 if member or book not found.

- **POST /loans/return** — Return a book. Body: `{ "loan_id" }`.  
  Loan must exist and not already returned. Sets `returned_at` to now and increments the book’s `available_copies` by 1. Returns 400 if loan already returned, 404 if loan not found.

- **GET /loans** — List all loans (optional skip, limit).

Borrow and return are transactional: on any failure the session is rolled back so book copy counts stay consistent.

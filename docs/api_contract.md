# API contract

Short reference for all HTTP endpoints, with example request/response shapes. Base URLs:

- Auth Service: `http://localhost:8000`
- Library Service: `http://localhost:8001`

---

## Auth Service (port 8000)

### POST /auth/register

Create a new user. Password is hashed with bcrypt; response never includes the password.

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "secret123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "created_at": "2025-02-02T12:00:00Z"
}
```

**Errors:** 400 if email already registered.

---

### POST /auth/login

Log in with email and password. Returns a JWT access token.

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "secret123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Errors:** 401 if email or password is wrong.

---

### GET /auth/me

Return the current user. Requires `Authorization: Bearer <token>` (the token from login).

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "created_at": "2025-02-02T12:00:00Z"
}
```

**Errors:** 401 if missing or invalid token.

---

### GET /health

Health check. No body.

**Response (200):**
```json
{
  "status": "ok",
  "service": "auth_service"
}
```

---

## Library Service (port 8001)

### GET /health

**Response (200):**
```json
{
  "status": "ok",
  "service": "library_service"
}
```

---

### Books

**POST /books** — Create a book.

Request:
```json
{
  "title": "Clean Code",
  "author": "Robert Martin",
  "isbn": "978-0132350884",
  "total_copies": 2,
  "available_copies": 2
}
```
(`available_copies` is optional; if omitted it defaults to `total_copies`.)

Response (201): same shape as below with `id` and `created_at`.

**GET /books** — List books. Query params: `skip`, `limit` (optional). Response (200): array of book objects.

**GET /books/{id}** — Get one book. Response (200): one book object. 404 if not found.

**PUT /books/{id}** — Update a book. Body can include any of: `title`, `author`, `isbn`, `total_copies`, `available_copies` (all optional). Response (200): updated book. 400 for validation errors (e.g. available_copies > total_copies), 404 if book not found.

**DELETE /books/{id}** — Delete a book. Response: 204 no content. 404 if not found.

**Book object shape:**
```json
{
  "id": 1,
  "title": "Clean Code",
  "author": "Robert Martin",
  "isbn": "978-0132350884",
  "total_copies": 2,
  "available_copies": 1,
  "created_at": "2025-02-02T12:00:00Z"
}
```

---

### Members

**POST /members** — Create a member.

Request:
```json
{
  "full_name": "Jane Doe",
  "email": "jane@example.com"
}
```

Response (201): member object with `id`, `full_name`, `email`, `created_at`. 400 if email already exists.

**GET /members** — List members. Query params: `skip`, `limit`. Response (200): array of member objects.

**GET /members/{id}** — Get one member. Response (200): one member. 404 if not found.

**GET /members/{id}/loans** — List loans for that member only. Query params: `skip`, `limit`. Response (200): array of loan objects.

**PUT /members/{id}** — Update a member. Body: `full_name`, `email` (optional). Response (200): updated member. 400 if new email already used, 404 if member not found.

**DELETE /members/{id}** — Delete a member. Response: 204. 404 if not found.

**Member object shape:**
```json
{
  "id": 1,
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "created_at": "2025-02-02T12:00:00Z"
}
```

---

### Loans

**POST /loans/borrow** — Borrow a book. Member and book must exist; book must have `available_copies > 0`. Creates a loan and decrements `available_copies` by 1.

Request:
```json
{
  "member_id": 1,
  "book_id": 1
}
```

Response (200): loan object (see below). 400 if no copies available, 404 if member or book not found.

**POST /loans/return** — Return a book. Sets `returned_at` and increments the book’s `available_copies` by 1.

Request:
```json
{
  "loan_id": 1
}
```

Response (200): updated loan with `returned_at` set. 400 if loan already returned, 404 if loan not found.

**GET /loans** — List all loans. Query params: `skip`, `limit`. Response (200): array of loan objects.

**Loan object shape:**
```json
{
  "id": 1,
  "member_id": 1,
  "book_id": 1,
  "borrowed_at": "2025-02-02T12:00:00Z",
  "due_date": "2025-02-16T12:00:00Z",
  "returned_at": null
}
```
When returned, `returned_at` is set to the return time.

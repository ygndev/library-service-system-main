# Architecture

This document explains how the Library Service System monorepo is structured and why it is built this way.

## Monorepo structure

The repo is a **monorepo**: one repository that holds more than one application. Here we have two separate services:

- **auth_service** — Handles user registration, login, and JWT tokens. Runs on port 8000.
- **library_service** — Handles books, members, and loans (borrow/return). Runs on port 8001.

They are independent: each has its own codebase, database (SQLite file), and you can run one without the other. There is no shared database or shared code between them in this project.

```
library_service_system_main/
├── services/
│   ├── auth_service/      # Port 8000
│   └── library_service/   # Port 8001
├── docker-compose.yml
└── docs/
```

## Layered architecture (per service)

Both services use the same **layered architecture**. The idea is to split code by responsibility so that each layer has a clear job.

The flow of a request is:

**api/routers** → **services** → **repositories** → **models** + **core**

In plain terms:

1. **api/routers** — HTTP layer. Receives the request, checks the body/params, calls the service, and returns JSON. Routers do not contain business logic or database code.

2. **services** — Business logic. Rules like “you can only borrow if there are copies left” or “available_copies cannot exceed total_copies” live here. Services use repositories to read/write data.

3. **repositories** — Database access. They know how to create, get, update, and delete rows (e.g. Book, Member, Loan). They talk to the DB; they do not decide business rules.

4. **models** — SQLAlchemy models. They describe the tables (columns, types, relationships). Used by repositories.

5. **core** — Shared stuff: config (settings, env vars), database connection (engine, session), and in auth_service also security (password hashing, JWT, `get_current_user`).

So: **routers** handle HTTP, **services** handle rules, **repositories** handle persistence, **models** describe the data, **core** holds config and DB setup.

## Why this separation helps

- **Testability** — You can test the service layer with a fake or in-memory DB without starting the web server. Tests use the same layers (e.g. TestClient calls the API, which uses real services and repos).

- **Maintainability** — If you change how you store data (e.g. different DB), you mainly touch repositories and maybe models, not the business rules in services. If you change an API shape, you mainly touch routers and schemas.

- **Clarity** — Each folder has a clear role. New developers can find where to add a new rule (service) or a new endpoint (router) quickly.

## Patterns we use

- **Repository pattern** — Repositories wrap database access (e.g. `BookRepository`, `LoanRepository`). The rest of the app uses these classes instead of writing SQL or session code everywhere.

- **Service layer** — Business logic lives in service classes (e.g. `BookService`, `LoanService`). Routers call services; services call repositories.

- **Dependency Injection via FastAPI `Depends`** — The database session is injected into route handlers (e.g. `db: Session = Depends(get_db)`). FastAPI creates one session per request and closes it after. We do not create global singletons for the DB session; each request gets its own.

## SQLite and schema changes

- Each service uses **SQLite** with its own file (e.g. `auth_service/data/auth.db`, `library_service/data/library.db`). This is for local development and simplicity.

- Tables are created on startup via `Base.metadata.create_all(bind=engine)`. This project **does not use migration tools** (no Alembic). So if you change a model (add/remove column, change type), the existing DB file is not updated automatically. You need to **reset the DB**: delete the `.db` file (or use `docker-compose down -v` if you use Docker volumes) and start the app again so it creates fresh tables. See the runbook for exact steps.

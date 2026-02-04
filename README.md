# library-service-system

Monorepo containing two independent REST services built with FastAPI and Layered Architecture.

## Services

| Service           | Description              | Port |
|-------------------|--------------------------|------|
| auth_service      | Authentication & users    | 8000 |
| library_service   | Library catalog & books  | 8001 |

## Architecture (per service)

- **api/** — Routers (HTTP handlers)
- **services/** — Business logic
- **repositories/** — Database access
- **models/** — SQLAlchemy models
- **core/** — Config, DB, security
- **tests/** — Pytest tests

Each service uses its own SQLite database file.

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)

## Run locally (without Docker)

### Auth Service

```bash
cd services/auth_service
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Library Service

```bash
cd services/library_service
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

## Run with Docker Compose

From the repository root:

```bash
docker-compose up --build
```

- Auth Service: http://localhost:8000  
- Library Service: http://localhost:8001  

## Health check

Both services expose a health endpoint:

```bash
curl http://localhost:8000/health   # auth_service
curl http://localhost:8001/health   # library_service
```

## Run tests

```bash
# Auth Service
cd services/auth_service
pip install -r requirements.txt
python -m pytest

# Library Service
cd services/library_service
pip install -r requirements.txt
python -m pytest
```

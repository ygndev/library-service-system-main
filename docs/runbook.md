# Runbook

How to run, test, and fix common issues for the Library Service System.

## Run with Docker

From the **repo root**:

```bash
docker-compose up --build
```

- Auth Service: http://localhost:8000  
- Library Service: http://localhost:8001  

To run in the background:

```bash
docker-compose up --build -d
```

To stop and remove containers (and volumes, so DB data is wiped):

```bash
docker-compose down -v
```

## Run locally (without Docker)

You need Python 3.11+ and two terminals (one per service).

**Auth Service (port 8000):**
```bash
cd services/auth_service
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Library Service (port 8001):**
```bash
cd services/library_service
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

Each service creates its own SQLite DB under `services/<service>/data/` (e.g. `auth.db`, `library.db`) if the path in config points there.

## Healthcheck URLs

Use these to check that the services are up:

- Auth: http://localhost:8000/health  
- Library: http://localhost:8001/health  

Expected response shape: `{ "status": "ok", "service": "auth_service" }` or `"library_service"`.

You can use them in scripts or load balancers as health checks.

## Run tests

From the repo root, run each service’s tests from its own folder.

**Auth Service:**
```bash
cd services/auth_service
pip install -r requirements.txt
python -m pytest tests/ -v
```

**Library Service:**
```bash
cd services/library_service
pip install -r requirements.txt
python -m pytest tests/ -v
```

Tests use in-memory SQLite (set in `tests/conftest.py`), so they do not touch the real `.db` files and do not need a DB reset.

## Reset the SQLite DB safely

When you change models (add/remove columns, etc.) there are no migrations in this project. To get a clean schema you must remove the DB file and let the app create it again on next start.

**Local run:**

- Auth: delete `services/auth_service/data/auth.db` (if it exists).  
- Library: delete `services/library_service/data/library.db` (if it exists).  

Then start the app again; it will create new empty tables.

**Docker:**

Volumes hold the DB files. To reset everything (containers + volumes):

```bash
docker-compose down -v
docker-compose up --build
```

That removes the volumes, so on the next `up` the services start with a fresh DB.

## Common troubleshooting

**“Not Found” or wrong behavior after code changes**

- If you use Docker, the image may be outdated. Rebuild without cache:
  ```bash
  docker-compose build --no-cache
  docker-compose up
  ```
- If you run locally, make sure you restarted uvicorn after changing code (e.g. stop and run `uvicorn` again, or rely on `--reload`).

**Port already in use**

- Another process is using 8000 or 8001. Either stop that process or change the port, e.g.:
  ```bash
  uvicorn main:app --reload --host 0.0.0.0 --port 8002
  ```

**Tests fail with “no such table” or similar**

- Tests are supposed to use in-memory SQLite. Ensure you’re running from the service directory (e.g. `services/auth_service`) so that `conftest.py` is loaded and `DATABASE_URL` is set to `sqlite:///:memory:` before the app is imported. Run: `python -m pytest tests/ -v` from that directory.

**Schema changed but DB still has old columns**

- Delete the `.db` file (or run `docker-compose down -v`) and start again so tables are recreated. See “Reset the SQLite DB safely” above.

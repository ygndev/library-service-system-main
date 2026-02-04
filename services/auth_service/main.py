from pathlib import Path
from fastapi import FastAPI
from core.database import engine
from core.config import settings
from models.base import Base
from models.user import User  # noqa: F401 - register table with Base.metadata
from api.routers import health, auth

# Ensure data dir exists for SQLite
if "sqlite" in settings.database_url:
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Service", version="1.0.0")

app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])

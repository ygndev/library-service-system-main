from pathlib import Path
from fastapi import FastAPI
from core.database import engine
from core.config import settings
from models.base import Base
from models.book import Book  # noqa: F401 - register table
from models.member import Member  # noqa: F401 - register table
from models.loan import Loan  # noqa: F401 - register table
from api.routers import health, books, members, loans

# Ensure data dir exists for SQLite
if "sqlite" in settings.database_url and ":memory:" not in settings.database_url:
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library Service", version="1.0.0")

app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(books.router, prefix="/books", tags=["books"])
app.include_router(members.router, prefix="/members", tags=["members"])
app.include_router(loans.router, prefix="/loans", tags=["loans"])

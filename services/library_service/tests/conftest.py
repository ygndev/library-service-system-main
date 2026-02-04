# Use in-memory SQLite for tests so each run gets a fresh DB.
# Set before any test module imports main (pytest loads conftest first).
import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

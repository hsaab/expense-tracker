"""Pytest fixtures: in-memory DB and API client."""

from __future__ import annotations

import os

# Configure env before importing application modules (settings + engine).
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["PLAID_CLIENT_ID"] = "test_client"
os.environ["PLAID_SECRET"] = "test_secret"
os.environ["PLAID_ENV"] = "sandbox"
os.environ["CORS_ORIGINS"] = "http://localhost:5173"

from app.config import get_settings

get_settings.cache_clear()

from fastapi.testclient import TestClient
import pytest

from app.database import Base, SessionLocal, engine, get_db
from app.main import app


@pytest.fixture
def db_session():
    """Fresh schema per test, shared in-memory engine (StaticPool)."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

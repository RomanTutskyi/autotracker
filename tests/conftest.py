
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.services.rate_limit import rate_limiter


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    monkeypatch.setattr(main_module, "engine", engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(rate_limiter, "limit", 60)

    with rate_limiter.lock:
        rate_limiter.requests.clear()

    try:
        with TestClient(app) as test_client:
            yield test_client

            Base.metadata.drop_all(bind=engine)

    finally:
        app.dependency_overrides.clear()

        with rate_limiter.lock:
            rate_limiter.requests.clear()

        engine.dispose()


@pytest.fixture
def headers():
    return {
        "X-API-Key": settings.api_key.get_secret_value()
    }


@pytest.fixture
def car(client, headers):
    response = client.post(
        "/cars",
        headers=headers,
        json={
            "brand": "Volkswagen",
            "model": "Passat B8",
            "year": 2018,
            "license_plate": "PYTEST001",
            "mileage": 100000,
        },
    )

    assert response.status_code == 201

    return response.json()

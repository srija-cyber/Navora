from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import engine, get_session
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        try:
            yield client
        finally:
            app.dependency_overrides.clear()


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": settings.app_name, "status": "running"}


def test_liveness(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready(client):
    origin = settings.cors_origins[0]
    response = client.get("/health/ready", headers={"Origin": origin})
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert response.json() == {"status": "ready", "database": "ok", "postgis": "ok"}


@pytest.mark.parametrize("error", [OperationalError, ProgrammingError],
                         ids=["database_down", "missing_postgis_function"])
def test_unavailable(client, error):
    session = Mock(spec=Session)
    session.scalar.side_effect = error(None, None, Exception("private details"))
    app.dependency_overrides[get_session] = lambda: session
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Service unavailable"}
    assert client.get("/health").status_code == 200


def test_postgis():
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT postgis_lib_version()"))

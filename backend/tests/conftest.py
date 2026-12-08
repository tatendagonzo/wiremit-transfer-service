"""Shared fixtures for API integration tests."""

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import DATABASE_URL, get_db
from app.main import app


@pytest.fixture(scope="session")
def test_engine():
    """Connect exclusively to the dedicated test database."""

    test_url = DATABASE_URL.set(
        database="wiremit_test"
    )

    engine = create_engine(
        test_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )

    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(test_engine):
    """Provide an isolated API client for each test."""

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
        session.close()
        transaction.rollback()
        connection.close()
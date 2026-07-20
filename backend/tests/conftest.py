import os

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:////private/tmp/sologidi-v5-tests.db"
os.environ["LOCAL_DATABASE_URL"] = os.environ["DATABASE_URL"]

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

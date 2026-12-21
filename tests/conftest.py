import os
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from fastapi.testclient import TestClient
import pytest

load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError("TEST_DATABASE_URL is missing from .env")

if make_url(TEST_DATABASE_URL).database != "FixIt_test":
    raise ValueError("Tests must use the FixIt_test database")

os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from app.database import engine, SessionLocal, get_db
from app.models import Base
from app.main import app

@pytest.fixture
def test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield db
    finally:
        app.dependency_overrides.clear()
        db.close()

@pytest.fixture
def client(test_db):
    return TestClient(app)
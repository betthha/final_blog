import os
import tempfile
import pytest

os.environ["DATABASE_URL"] = "sqlite:///./_test.db"
os.environ.setdefault("SESSION_SECRET", "test-secret")


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db import Base, get_db


@pytest.fixture(autouse=True)
def _disable_redis_cache(monkeypatch):
    # чтобы тесты не зависели от Redis
    from app.services import cache as cache_module

    store = {}

    def fake_get(key: str):
        return store.get(key)

    def fake_set(key: str, value, ttl: int = 60):
        store[key] = value

    monkeypatch.setattr(cache_module, "cache_get", fake_get)
    monkeypatch.setattr(cache_module, "cache_set", fake_set)
    yield


@pytest.fixture()
def db_session():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    engine = create_engine(
        f"sqlite:///{path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        try:
            os.remove(path)
        except OSError:
            pass


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()

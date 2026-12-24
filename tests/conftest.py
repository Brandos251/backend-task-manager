import asyncio
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest
import pytest_asyncio
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.main import app
from app.db.session import get_session
from app.core import redis as redis_module
from app.services import project as project_service
from app.dependencies import rate_limit


load_dotenv()

TEST_DB_NAME = os.environ["TEST_DB_NAME"]
TEST_REDIS_URL = os.environ["TEST_REDIS_URL"]

# Защита от случайного запуска тестов не на тестовой БД
if TEST_DB_NAME == os.environ["DB_NAME"] or not TEST_DB_NAME.endswith("_test"):
    raise RuntimeError("Небезопасное имя тестовой БД")

# Защита от случайной очистки основного Redis
if TEST_REDIS_URL != "redis://127.0.0.1:6380/0" or urlsplit(os.environ["REDIS_URL"]).port == 6380:
    raise RuntimeError("Небезопасный адрес тестового Redis")

TEST_DATABASE_URL = (
    f"postgresql+psycopg://"
    f"{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{TEST_DB_NAME}"
)


# Совместимость асинхронного psycopg с Windows
def pytest_asyncio_loop_factories():
    return {"selector": asyncio.SelectorEventLoop}

@pytest.fixture(scope="session")
def prepare_database():
    env = os.environ.copy()
    env["DB_NAME"] = TEST_DB_NAME

    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        env=env,
        cwd=Path(__file__).resolve().parents[1],
        check=True
    )

@pytest_asyncio.fixture
async def test_engine(prepare_database):
    engine = create_async_engine(TEST_DATABASE_URL)

    try:
        yield engine
    finally:
        await engine.dispose()

@pytest_asyncio.fixture
async def test_session(test_engine):
    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        try:
            async with AsyncSession(bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
                yield session
        finally:
            await transaction.rollback()

@pytest_asyncio.fixture
async def test_redis(monkeypatch):
    async with Redis.from_url(TEST_REDIS_URL, decode_responses=True, socket_connect_timeout=0.5, socket_timeout=0.5) as redis:
        await redis.flushdb()

        monkeypatch.setattr(redis_module, "redis_client", redis)
        monkeypatch.setattr(project_service, "redis_client", redis)
        monkeypatch.setattr(rate_limit, "redis_client", redis)

        try:
            yield redis
        finally:
            await redis.flushdb()

@pytest_asyncio.fixture
async def client(test_session, test_redis):
    async def override_get_session():
        yield test_session

    app.dependency_overrides[get_session] = override_get_session

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_session, None)

@pytest.fixture
def user_data():
    return {"name": "Test User", "email": "pytest.user@example.com","phone": "+79990000001", "password": "TestPassword123"}

@pytest_asyncio.fixture
async def registered_user(client, user_data):
    response = await client.post("/auth/register", json=user_data)

    assert response.status_code == 201, response.text

    return response.json()

@pytest_asyncio.fixture
async def access_token(client, registered_user, user_data):
    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 200, response.text

    return response.json()["access_token"]

@pytest.fixture
def auth_headers(access_token):
    return {"Authorization": f"Bearer {access_token}"}

@pytest.fixture
def project_data():
    return {"name": "Test Project"}

@pytest_asyncio.fixture
async def created_project(client, auth_headers, project_data):
    response = await client.post("/db/projects/", json=project_data, headers=auth_headers)

    assert response.status_code == 201, response.text

    return response.json()

@pytest.fixture
def task_data(created_project):
    return {"title": "Test Task", "description": "Test task description", "status": "new", "priority": 1, "project_id": created_project["id"]}

@pytest_asyncio.fixture
async def created_task(client, auth_headers, task_data):
    response = await client.post("/db/tasks/", json=task_data, headers=auth_headers)

    assert response.status_code == 201, response.text

    return response.json()

@pytest.fixture
def comment_data():
    return {"comment": "Test Comment"}

@pytest_asyncio.fixture
async def created_comment(client, auth_headers, created_task, comment_data):
    response = await client.post(f"/db/tasks/{created_task['id']}/comments", json=comment_data, headers=auth_headers)

    assert response.status_code == 201, response.text

    return response.json()

@pytest.fixture
def second_user_data(user_data):
    return {**user_data, "name": "Second Test User", "email": "pytest.second@example.com", "phone": "+79990000003"}

@pytest_asyncio.fixture
async def second_auth_headers(client, second_user_data):
    response = await client.post("/auth/register", json=second_user_data)

    assert response.status_code == 201, response.text

    response = await client.post("/auth/login",
        data={"username": second_user_data["email"], "password": second_user_data["password"]})

    assert response.status_code == 200, response.text

    return {"Authorization": f"Bearer {response.json()['access_token']}"}
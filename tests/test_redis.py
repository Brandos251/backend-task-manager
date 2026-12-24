import json
import asyncio
from unittest.mock import AsyncMock, Mock

import pytest
from redis.exceptions import ConnectionError as RedisConnectionError

from app.repositories import project as project_repository


async def test_redis_connection(test_redis):
    assert await test_redis.ping() is True

    await test_redis.set("pytest:connection", "ok", ex=60)

    result = await test_redis.get("pytest:connection")

    assert result == "ok"

async def test_projects_cache(client, auth_headers, registered_user, created_project, test_redis, monkeypatch):
    cache_key = f"projects:{registered_user['id']}:all"

    # До первого запроса кэш отсутствует
    assert await test_redis.get(cache_key) is None

    response = await client.get("/db/projects/", headers=auth_headers)

    assert response.status_code == 200

    # После запроса проверяем содержимое кэша
    cached_projects = await test_redis.get(cache_key)

    assert cached_projects is not None
    assert json.loads(cached_projects) == response.json()

    ttl = await test_redis.ttl(cache_key)

    assert 0 < ttl <= 60

    # Запрещаем повторное обращение к репозиторию проектов
    repository_mock = AsyncMock(side_effect=AssertionError("Unexpected repository call"))

    monkeypatch.setattr(project_repository, "get_projects", repository_mock)

    second_response = await client.get("/db/projects/", headers=auth_headers)

    assert second_response.status_code == 200
    assert second_response.json() == response.json()

    repository_mock.assert_not_awaited()

@pytest.mark.parametrize("method, expected_status", [ ("POST", 201), ("PATCH", 200), ("DELETE", 200)])
async def test_projects_cache_invalidation(client, auth_headers, registered_user, created_project, test_redis, method, expected_status):
    owner_id = registered_user["id"]

    # Заполняем кэш для всех вариантов фильтрации
    for params in [{}, {"is_archived": True}, {"is_archived": False}]:
        response = await client.get("/db/projects/", params=params, headers=auth_headers)

        assert response.status_code == 200

    cache_keys = [f"projects:{owner_id}:all", f"projects:{owner_id}:true", f"projects:{owner_id}:false"]

    for key in cache_keys:
        assert await test_redis.get(key) is not None

    if method == "POST":
        url = "/db/projects/"
        request_data = {"name": "New Cached Project"}

    elif method == "PATCH":
        url = f"/db/projects/{created_project['id']}"
        request_data = {"name": "Updated Cached Project"}

    else:
        url = f"/db/projects/{created_project['id']}"
        request_data = None

    response = await client.request(method,url, json=request_data, headers=auth_headers)

    assert response.status_code == expected_status

    # После изменения данных все варианты кэша должны исчезнуть
    for key in cache_keys:
        assert await test_redis.get(key) is None

async def test_login_rate_limit(client, registered_user, user_data, test_redis):
    login_data = {"username": user_data["email"], "password": "WrongPassword123"}

    for _ in range(5):
        response = await client.post("/auth/login", data=login_data)

        assert response.status_code == 401

    keys = [key async for key in test_redis.scan_iter(match="rate_limit:login:*")]

    assert len(keys) == 1
    assert await test_redis.get(keys[0]) == "5"

    ttl = await test_redis.ttl(keys[0])

    assert 0 < ttl <= 60

    response = await client.post("/auth/login", data=login_data)

    assert response.status_code == 429

    # Даже правильный пароль не позволяет обойти блокировку
    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 429

async def test_login_rate_limit_reset(client, registered_user, user_data, test_redis):
    response = await client.post("/auth/login", data={"username": user_data["email"], "password": "WrongPassword123"})

    assert response.status_code == 401

    keys = [key async for key in test_redis.scan_iter(match="rate_limit:login:*")]

    assert len(keys) == 1

    cache_key = keys[0]

    assert await test_redis.get(cache_key) == "1"

    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 200
    assert await test_redis.get(cache_key) is None

async def test_login_rate_limit_expiration(client, registered_user, user_data, test_redis):
    login_data = {"username": user_data["email"], "password": "WrongPassword123"}

    for _ in range(5):
        response = await client.post("/auth/login", data=login_data)

        assert response.status_code == 401

    response = await client.post("/auth/login", data=login_data)

    assert response.status_code == 429

    keys = [key async for key in test_redis.scan_iter(match="rate_limit:login:*")]

    assert len(keys) == 1

    cache_key = keys[0]

    # Сокращаем TTL, чтобы не ждать 60 секунд
    await test_redis.expire(cache_key, 1)

    async with asyncio.timeout(5):
        while await test_redis.exists(cache_key):
            await asyncio.sleep(0.05)

    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 200

async def test_projects_cache_fail_open(client, auth_headers, created_project, test_redis, monkeypatch):
    get_mock = AsyncMock(side_effect=RedisConnectionError("Redis unavailable"))

    setex_mock = AsyncMock(side_effect=RedisConnectionError("Redis unavailable"))

    monkeypatch.setattr(test_redis, "get", get_mock)
    monkeypatch.setattr(test_redis, "setex", setex_mock)

    response = await client.get("/db/projects/", headers=auth_headers)

    assert response.status_code == 200

    assert any(project["id"] == created_project["id"] for project in response.json())

    get_mock.assert_awaited_once()
    setex_mock.assert_awaited_once()

async def test_projects_cache_invalidation_fail_open(client, auth_headers, created_project, test_redis, monkeypatch):
    scan_mock = Mock(side_effect=RedisConnectionError("Redis unavailable"))

    monkeypatch.setattr(test_redis, "scan_iter", scan_mock)

    response = await client.patch(f"/db/projects/{created_project['id']}", json={"name": "Updated Without Redis"}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Without Redis"

    scan_mock.assert_called_once()   

async def test_login_rate_limit_fail_open(client, registered_user, user_data, test_redis, monkeypatch):
    get_mock = AsyncMock(side_effect=RedisConnectionError("Redis unavailable"))

    incr_mock = AsyncMock(side_effect=RedisConnectionError("Redis unavailable"))

    delete_mock = AsyncMock(side_effect=RedisConnectionError("Redis unavailable"))

    monkeypatch.setattr(test_redis, "get", get_mock)
    monkeypatch.setattr(test_redis, "incr", incr_mock)
    monkeypatch.setattr(test_redis, "delete", delete_mock)

    response = await client.post("/auth/login", data={"username": user_data["email"], "password": "WrongPassword123"})

    assert response.status_code == 401

    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 200
    assert response.json()["access_token"]

    assert get_mock.await_count == 2
    incr_mock.assert_awaited_once()
    delete_mock.assert_awaited_once()
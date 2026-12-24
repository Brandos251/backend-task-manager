import pytest

from sqlalchemy import select

from app.models import User


async def test_register_user(client, user_data, test_session):
    response = await client.post("/auth/register", json=user_data)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == user_data["name"]
    assert data["email"] == user_data["email"]
    assert data["phone"] == user_data["phone"]
    assert data["is_active"] is True

    assert "password" not in data
    assert "password_hash" not in data

    user = await test_session.scalar(select(User).where(User.email == user_data["email"]))

    assert user is not None
    assert user.password_hash is not None
    assert user.password_hash != user_data["password"]

async def test_register_duplicate_email(client, registered_user, user_data):
    response = await client.post("/auth/register", json=user_data)

    assert response.status_code == 409

async def test_login_success(client, registered_user, user_data):
    response = await client.post("/auth/login", data={"username": user_data["email"], "password": user_data["password"]})

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"

@pytest.mark.parametrize("field, value", [("password", "WrongPassword123"),("username", "nonexistent@example.com")])
async def test_login_invalid_credentials(client, registered_user, user_data, field, value):
    login_data = {"username": user_data["email"], "password": user_data["password"]}

    login_data[field] = value

    response = await client.post("/auth/login", data=login_data)

    assert response.status_code == 401

async def test_get_me_with_token(client, registered_user, auth_headers):
    response = await client.get("/db/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == registered_user["id"]
    assert response.json()["email"] == registered_user["email"]

async def test_get_me_without_token(client):
    response = await client.get("/db/users/me")

    assert response.status_code == 401

async def test_get_me_with_invalid_token(client):
    response = await client.get("/db/users/me", headers={"Authorization": "Bearer invalid_token"})

    assert response.status_code == 401
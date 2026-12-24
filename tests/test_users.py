async def test_update_me(client, auth_headers, registered_user):
    update_data = {"name": "Updated Test User", "email": "updated.user@example.com", "phone": "+79990000002"}

    response = await client.patch("/db/users/me", json=update_data, headers=auth_headers)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == registered_user["id"]
    assert data["name"] == update_data["name"]
    assert data["email"] == update_data["email"]
    assert data["phone"] == update_data["phone"]

    response = await client.get("/db/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == update_data["email"]

async def test_update_me_duplicate_email(client, auth_headers, user_data):
    second_user_data = {**user_data, "name": "Second Test User", "email": "pytest.second@example.com", "phone": "+79990000003"}

    response = await client.post("/auth/register", json=second_user_data)

    assert response.status_code == 201

    response = await client.patch("/db/users/me", json={"email": second_user_data["email"]}, headers=auth_headers)

    assert response.status_code == 409

    response = await client.get("/db/users/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == user_data["email"]

async def test_update_me_invalid_data(client, auth_headers):
    response = await client.patch("/db/users/me", json={"name": ""}, headers=auth_headers)

    assert response.status_code == 422

async def test_delete_me(client, auth_headers):
    response = await client.delete("/db/users/me", headers=auth_headers)

    assert response.status_code == 200

    response = await client.get("/db/users/me", headers=auth_headers)

    assert response.status_code == 401

async def test_update_me_without_token(client):
    response = await client.patch("/db/users/me", json={"name": "Updated User"})

    assert response.status_code == 401

async def test_delete_me_without_token(client):
    response = await client.delete("/db/users/me")

    assert response.status_code == 401
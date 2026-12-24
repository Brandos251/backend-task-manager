import pytest

from app.models import User

async def test_get_projects_only_owned(client, auth_headers, second_auth_headers, created_project):
    response = await client.get("/db/projects/", headers=auth_headers)

    assert response.status_code == 200
    assert any(project["id"] == created_project["id"] for project in response.json())

    response = await client.get("/db/projects/", headers=second_auth_headers)

    assert response.status_code == 200
    assert response.json() == []

async def test_get_tasks_only_owned(client, second_auth_headers, created_task):
    response = await client.get("/db/tasks/", headers=second_auth_headers)

    assert response.status_code == 200
    assert response.json() == []

@pytest.mark.parametrize("method, request_data", [("GET", None), ("PATCH", {"name": "Forbidden Update"}), ("DELETE", None)])
async def test_access_to_foreign_project(client, auth_headers, second_auth_headers, created_project, method, request_data):
    url = f"/db/projects/{created_project['id']}"

    response = await client.request(method, url, json=request_data, headers=second_auth_headers)

    assert response.status_code == 404

    response = await client.get(url, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["name"] == created_project["name"]

async def test_get_foreign_project_tasks(client, second_auth_headers, created_project):
    response = await client.get(f"/db/projects/{created_project['id']}/tasks", headers=second_auth_headers)

    assert response.status_code == 404

@pytest.mark.parametrize("method, request_data", [("GET", None), ("PATCH", {"title": "Forbidden Update"}), ("DELETE", None)])
async def test_access_to_foreign_task(client, auth_headers, second_auth_headers, created_task, method, request_data):
    url = f"/db/tasks/{created_task['id']}"

    response = await client.request(method, url, json=request_data, headers=second_auth_headers)

    assert response.status_code == 404

    response = await client.get(url, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["title"] == created_task["title"]

async def test_create_task_in_foreign_project(client, second_auth_headers, task_data):
    response = await client.post("/db/tasks/", json=task_data, headers=second_auth_headers)

    assert response.status_code == 404

async def test_move_task_to_foreign_project(client, auth_headers, second_auth_headers, created_task):
    response = await client.post("/db/projects/", json={"name": "Foreign Project"}, headers=second_auth_headers)

    assert response.status_code == 201

    foreign_project_id = response.json()["id"]

    response = await client.patch(f"/db/tasks/{created_task['id']}", json={"project_id": foreign_project_id}, headers=auth_headers)

    assert response.status_code == 404

    response = await client.get(f"/db/tasks/{created_task['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["project_id"] == created_task["project_id"]

@pytest.mark.parametrize("method, request_data", [("GET", None), ("POST", {"comment": "Forbidden Comment"})])
async def test_access_to_foreign_task_comments(client, second_auth_headers, created_task, method, request_data):
    response = await client.request(method, f"/db/tasks/{created_task['id']}/comments", json=request_data, headers=second_auth_headers)

    assert response.status_code == 404

@pytest.mark.parametrize("method, request_data", [("GET", None), ("PATCH", {"comment": "Forbidden Update"}), ("DELETE", None)])
async def test_access_to_foreign_comment(client, auth_headers, second_auth_headers, created_task, created_comment, method, request_data):
    url = (
        f"/db/tasks/{created_task['id']}"
        f"/comments/{created_comment['id']}"
    )

    response = await client.request(method, url, json=request_data, headers=second_auth_headers)

    assert response.status_code == 404

    response = await client.get(url, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["comment"] == created_comment["comment"]

async def test_inactive_user(client, auth_headers, registered_user, test_session):
    user = await test_session.get(User, registered_user["id"])

    user.is_active = False

    await test_session.commit()

    response = await client.get("/db/users/me", headers=auth_headers)

    assert response.status_code == 403
import pytest


async def test_create_project(client, auth_headers, project_data):
    response = await client.post("/db/projects/", json=project_data, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["name"] == project_data["name"]

async def test_get_projects(client, auth_headers, created_project):
    response = await client.get("/db/projects/", headers=auth_headers)

    assert response.status_code == 200

    projects = response.json()

    assert any(project["id"] == created_project["id"] for project in projects)

async def test_get_project(client, auth_headers, created_project):
    response = await client.get(f"/db/projects/{created_project['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == created_project["id"]
    assert response.json()["name"] == created_project["name"]

async def test_update_project(client, auth_headers, created_project):
    update_data = {"name": "Updated Project", "is_archived": True}

    response = await client.patch(f"/db/projects/{created_project['id']}", json=update_data, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["name"] == update_data["name"]
    assert response.json()["is_archived"] is True

async def test_delete_project(client, auth_headers, created_project):
    project_id = created_project["id"]

    response = await client.delete(f"/db/projects/{project_id}", headers=auth_headers)

    assert response.status_code == 200

    response = await client.get(f"/db/projects/{project_id}", headers=auth_headers)

    assert response.status_code == 404

async def test_get_project_not_found(client, auth_headers):
    response = await client.get("/db/projects/999999", headers=auth_headers)

    assert response.status_code == 404

async def test_get_project_tasks_empty(client, auth_headers, created_project):
    response = await client.get(f"/db/projects/{created_project['id']}/tasks", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []

@pytest.mark.parametrize("is_archived, expected", [(False, True), (True, False)])
async def test_filter_projects(client, auth_headers, created_project, is_archived, expected):
    response = await client.get("/db/projects/", params={"is_archived": is_archived}, headers=auth_headers)

    assert response.status_code == 200

    projects = response.json()

    found = any(project["id"] == created_project["id"] for project in projects)
    
    assert found == expected
async def test_create_task(client, auth_headers, task_data):
    response = await client.post("/db/tasks/", json=task_data, headers=auth_headers)

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["status"] == task_data["status"]
    assert data["priority"] == task_data["priority"]
    assert data["project_id"] == task_data["project_id"]

async def test_get_tasks(client, auth_headers, created_task):
    response = await client.get("/db/tasks/", headers=auth_headers)

    assert response.status_code == 200

    tasks = response.json()

    assert any(task["id"] == created_task["id"] for task in tasks)

async def test_get_task(client, auth_headers, created_task):
    response = await client.get(f"/db/tasks/{created_task['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == created_task["id"]
    assert response.json()["title"] == created_task["title"]

async def test_update_task(client, auth_headers, created_task):
    update_data = {"title": "Updated Task", "status": "in_progress", "priority": 2}

    response = await client.patch(f"/db/tasks/{created_task['id']}", json=update_data, headers=auth_headers)

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == update_data["title"]
    assert data["status"] == update_data["status"]
    assert data["priority"] == update_data["priority"]

async def test_delete_task(client, auth_headers, created_task):
    task_id = created_task["id"]

    response = await client.delete(f"/db/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == 200

    response = await client.get(f"/db/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == 404

async def test_get_task_not_found(client, auth_headers):
    response = await client.get("/db/tasks/999999", headers=auth_headers)

    assert response.status_code == 404

async def test_create_task_project_not_found(client, auth_headers, task_data):
    invalid_data = {**task_data, "project_id": 999999}

    response = await client.post("/db/tasks/", json=invalid_data, headers=auth_headers)

    assert response.status_code == 404

async def test_update_task_project_not_found(client, auth_headers,created_task):
    response = await client.patch(f"/db/tasks/{created_task['id']}", json={"project_id": 999999}, headers=auth_headers)

    assert response.status_code == 404

async def test_get_project_tasks(client, auth_headers, created_project, created_task):
    response = await client.get(f"/db/projects/{created_project['id']}/tasks", headers=auth_headers)

    assert response.status_code == 200

    tasks = response.json()

    assert any(task["id"] == created_task["id"] for task in tasks)

async def test_move_task_to_another_project(client, auth_headers, created_task):
    response = await client.post("/db/projects/", json={"name": "Second Project"}, headers=auth_headers)

    assert response.status_code == 201

    project_id = response.json()["id"]

    response = await client.patch(f"/db/tasks/{created_task['id']}", json={"project_id": project_id}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["project_id"] == project_id

async def test_delete_task_with_comments(client, auth_headers, created_task, created_comment):
    response = await client.delete(f"/db/tasks/{created_task['id']}", headers=auth_headers)

    assert response.status_code == 409
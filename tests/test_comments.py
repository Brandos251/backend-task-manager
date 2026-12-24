async def test_create_comment(client, auth_headers, created_task, comment_data):
    response = await client.post(f"/db/tasks/{created_task['id']}/comments", json=comment_data, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["comment"] == comment_data["comment"]

async def test_get_task_comments(client, auth_headers, created_task, created_comment):
    response = await client.get(f"/db/tasks/{created_task['id']}/comments", headers=auth_headers)

    assert response.status_code == 200

    comments = response.json()

    assert any(comment["id"] == created_comment["id"] for comment in comments)

async def test_get_comment(client, auth_headers, created_task, created_comment):
    response = await client.get(f"/db/tasks/{created_task['id']}/comments/{created_comment['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == created_comment["id"]
    assert response.json()["comment"] == created_comment["comment"]

async def test_update_comment(client, auth_headers, created_task, created_comment):
    update_data = {"comment": "Updated Comment"}

    response = await client.patch(f"/db/tasks/{created_task['id']}/comments/{created_comment['id']}", json=update_data, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["comment"] == update_data["comment"]

async def test_delete_comment(client, auth_headers, created_task, created_comment):
    url = f"/db/tasks/{created_task['id']}/comments/{created_comment['id']}"

    response = await client.delete(url, headers=auth_headers)

    assert response.status_code == 200

    response = await client.get(url, headers=auth_headers)

    assert response.status_code == 404

async def test_get_comment_not_found(client, auth_headers, created_task):
    response = await client.get(f"/db/tasks/{created_task['id']}/comments/999999", headers=auth_headers)

    assert response.status_code == 404

async def test_get_comments_of_nonexistent_task(client, auth_headers):
    response = await client.get("/db/tasks/999999/comments", headers=auth_headers)

    assert response.status_code == 404

async def test_create_comment_for_nonexistent_task(client, auth_headers, comment_data):
    response = await client.post("/db/tasks/999999/comments", json=comment_data, headers=auth_headers)

    assert response.status_code == 404

async def test_get_comment_for_wrong_task(client, auth_headers, task_data, created_comment):
    second_task_data = {**task_data, "title": "Second Test Task"}

    response = await client.post("/db/tasks/", json=second_task_data, headers=auth_headers)

    assert response.status_code == 201

    second_task_id = response.json()["id"]

    response = await client.get(f"/db/tasks/{second_task_id}/comments/{created_comment['id']}", headers=auth_headers)

    assert response.status_code == 404
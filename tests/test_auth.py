
def test_missing_key_is_rejected(anonymous_client):
    response = anonymous_client.get("/tasks")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "ApiKey"

def test_valid_key_is_accepted(client):
    response = client.get("/tasks")
    assert response.status_code == 200

# TODO 3: test_wrong_key_is_rejected. Use anonymous_client and send headers={"X-API-Key": "wrong-key"}. Expect 401.
def test_wrong_key_is_rejected(anonymous_client):
    response = anonymous_client.get("/tasks", headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "ApiKey"

# TODO 4: test_health_is_public anonymous_client.get("/health") must return 200.
def test_health_is_public(anonymous_client):
    response = anonymous_client.get("/health")
    assert response.status_code == 200

# TODO 5: test_fails_closed_without_configured_key(client, monkeypatch)
#   Remove the variable with monkeypatch.delenv("TASKBOARD_API_KEY"),
#   then call GET /tasks with the client that sends a key. Expect 503.
def test_fails_closed_without_configured_key(client, monkeypatch):
    monkeypatch.delenv("TASKBOARD_API_KEY")
    response = client.get("/tasks")
    assert response.status_code == 503
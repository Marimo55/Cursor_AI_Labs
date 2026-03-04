from conftest import auth_header, login_user, register_user


def test_register_success(client):
    res = register_user(client, "U1", "u1@test.com", "pass1234", "customer")
    assert res.status_code == 201
    assert res.get_json()["status"] == "success"


def test_register_duplicate_email(client):
    register_user(client, "U1", "u1@test.com", "pass1234", "customer")
    res = register_user(client, "U2", "u1@test.com", "pass1234", "customer")
    assert res.status_code == 409
    assert res.get_json()["code"] == "CONFLICT"


def test_login_success(client):
    register_user(client, "U1", "u1@test.com", "pass1234", "customer")
    res = client.post("/api/auth/login", json={"email": "u1@test.com", "password": "pass1234"})
    assert res.status_code == 200
    assert "access_token" in res.get_json()["data"]


def test_login_invalid_password(client):
    register_user(client, "U1", "u1@test.com", "pass1234", "customer")
    res = client.post("/api/auth/login", json={"email": "u1@test.com", "password": "wrong"})
    assert res.status_code == 403


def test_auth_required_on_tickets(client):
    res = client.get("/api/tickets")
    assert res.status_code == 401


def test_me_returns_user(client):
    register_user(client, "U1", "u1@test.com", "pass1234", "customer")
    token, _ = login_user(client, "u1@test.com", "pass1234")
    res = client.get("/api/auth/me", headers=auth_header(token))
    assert res.status_code == 200
    assert res.get_json()["data"]["user"]["email"] == "u1@test.com"

def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "FixIt"
    }

def test_user_registration(client):
    response = client.post(
        "/users/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Jane Doe"
    assert response.json()["email"] == "jane@example.com"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()

def test_duplicate_registration(client):
    user_data = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "SecurePass123"
    }

    client.post("/users/register", json=user_data)

    response = client.post("/users/register", json=user_data)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered"

def test_registration_short_password(client):
    response = client.post(
        "/users/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 422

def test_user_login(client):
    user_data = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "SecurePass123"
    }

    client.post("/users/register", json=user_data)

    response = client.post(
        "/users/login",
        json={
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

def test_login_wrong_password(client):
    client.post(
        "/users/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    response = client.post(
        "/users/login",
        json={
            "email": "jane@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_login_nonexistent_email(client):
    response = client.post(
        "/users/login",
        json={
            "email": "unknown@example.com",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"

def test_read_users_me(client):
    client.post(
        "/users/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    login_response = client.post(
        "/users/login",
        json={
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "jane@example.com"
    assert response.json()["name"] == "Jane Doe"

def test_read_users_me_without_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401

def test_read_users_me_with_invalid_token(client):
    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid.token.here"
        }
    )

    assert response.status_code == 401

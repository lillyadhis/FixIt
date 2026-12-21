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


def test_create_provider(client):
    client.post(
        "/users/register",
        json={
            "name": "John Provider",
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    login_response = client.post(
        "/users/login",
        json={
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/providers",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "John Plumbing",
            "phone": "0712345678",
            "service": "Plumbing"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Provider registered successfully!"
    assert response.json()["provider"]["name"] == "John Plumbing"
    assert response.json()["provider"]["service"] == "Plumbing"


def test_create_service_request(client):
    # Register provider
    client.post(
        "/users/register",
        json={
            "name": "John Provider",
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    # Log in provider
    provider_login = client.post(
        "/users/login",
        json={
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    provider_token = provider_login.json()["access_token"]

    # Create provider profile
    provider_response = client.post(
        "/providers",
        headers={
            "Authorization": f"Bearer {provider_token}"
        },
        json={
            "name": "John Plumbing",
            "phone": "0712345678",
            "service": "Plumbing"
        }
    )

    provider_id = provider_response.json()["provider"]["id"]

    # Register customer
    client.post(
        "/users/register",
        json={
            "name": "Jane Customer",
            "email": "customer@example.com",
            "password": "SecurePass123"
        }
    )

    # Log in customer
    customer_login = client.post(
        "/users/login",
        json={
            "email": "customer@example.com",
            "password": "SecurePass123"
        }
    )

    customer_token = customer_login.json()["access_token"]

    # Customer creates service request
    response = client.post(
        "/service-requests",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "provider_id": provider_id,
            "description": "I need help fixing my kitchen sink."
        }
    )

    assert response.status_code == 200
    assert response.json()["provider_id"] == provider_id
    assert response.json()["description"] == "I need help fixing my kitchen sink."
    assert response.json()["status"] == "pending"
    assert response.json()["reason"] is None


def test_create_request_for_nonexistent_provider(client):
    # Register customer
    client.post(
        "/users/register",
        json={
            "name": "Jane Customer",
            "email": "customer@example.com",
            "password": "SecurePass123"
        }
    )

    # Log in customer
    login_response = client.post(
        "/users/login",
        json={
            "email": "customer@example.com",
            "password": "SecurePass123"
        }
    )

    token = login_response.json()["access_token"]

    # Request a provider that doesn't exist
    response = client.post(
        "/service-requests",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "provider_id": 99999,
            "description": "I need help fixing my kitchen sink."
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Provider not found"


def test_user_cannot_request_own_provider_profile(client):
    # Register user
    client.post(
        "/users/register",
        json={
            "name": "John Provider",
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    # Log in
    login_response = client.post(
        "/users/login",
        json={
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    token = login_response.json()["access_token"]

    # Create provider profile using the same account
    provider_response = client.post(
        "/providers",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "John Plumbing",
            "phone": "0712345678",
            "service": "Plumbing"
        }
    )

    provider_id = provider_response.json()["provider"]["id"]

    # Try requesting own service
    response = client.post(
        "/service-requests",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "provider_id": provider_id,
            "description": "I need help fixing my own kitchen sink."
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "You cannot request services from your own provider profile."
    )


def test_customer_can_only_see_own_requests(client):
    # Register provider
    client.post(
        "/users/register",
        json={
            "name": "John Provider",
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    provider_login = client.post(
        "/users/login",
        json={
            "email": "provider@example.com",
            "password": "SecurePass123"
        }
    )

    provider_token = provider_login.json()["access_token"]

    # Create provider profile
    provider_response = client.post(
        "/providers",
        headers={"Authorization": f"Bearer {provider_token}"},
        json={
            "name": "John Plumbing",
            "phone": "0712345678",
            "service": "Plumbing"
        }
    )

    provider_id = provider_response.json()["provider"]["id"]

    # Register two customers
    client.post(
        "/users/register",
        json={
            "name": "Jane Customer",
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    client.post(
        "/users/register",
        json={
            "name": "Mike Customer",
            "email": "mike@example.com",
            "password": "SecurePass123"
        }
    )

    # Log in Jane
    jane_login = client.post(
        "/users/login",
        json={
            "email": "jane@example.com",
            "password": "SecurePass123"
        }
    )

    jane_token = jane_login.json()["access_token"]

    # Jane creates a request
    client.post(
        "/service-requests",
        headers={"Authorization": f"Bearer {jane_token}"},
        json={
            "provider_id": provider_id,
            "description": "Please fix my kitchen sink."
        }
    )

    # Log in Mike
    mike_login = client.post(
        "/users/login",
        json={
            "email": "mike@example.com",
            "password": "SecurePass123"
        }
    )

    mike_token = mike_login.json()["access_token"]

    # Mike creates a request
    client.post(
        "/service-requests",
        headers={"Authorization": f"Bearer {mike_token}"},
        json={
            "provider_id": provider_id,
            "description": "Please repair my bathroom tap."
        }
    )

    # Jane retrieves her requests
    response = client.get(
        "/service-requests",
        headers={"Authorization": f"Bearer {jane_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["description"] == "Please fix my kitchen sink."

def test_read_service_requests_without_token(client):
    response = client.get("/service-requests")

    assert response.status_code == 401

def test_create_request_with_short_description(client):
    client.post(
        "/users/register",
        json={
            "name": "Jane Customer",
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

    response = client.post(
        "/service-requests",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "provider_id": 99999,
            "description": "Help"
        }
    )

    assert response.status_code == 422

def test_customer_with_no_requests_gets_empty_list(client):
    client.post(
        "/users/register",
        json={
            "name": "Jane Customer",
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
        "/service-requests",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json() == []

import pytest

from conftest import new_email, register_user, strong_password


@pytest.mark.api
def test_users_register_empty_body_returns_422_with_field_errors(api):
    """Goal: verify server-side validation on user registration.
    Precondition: none.
    Expected: 422 status with validation errors for 'email' and 'password'."""
    response = api.post("/users/register", data={})
    assert response.status == 422, response.text()
    errors = response.json()
    assert "email" in errors and "password" in errors, errors


@pytest.mark.api
def test_users_register_leaked_password_is_rejected(api):
    """Goal: verify password policy rejects known leaked passwords.
    Precondition: none.
    Expected: 422 status and 'password' error in response."""
    response = register_user(api, new_email(), "Welcome01!")
    assert response.status == 422, response.text()
    assert "password" in response.json()


@pytest.mark.api
def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: verify bearer token grants access to user profile.
    Precondition: user registered by the session fixture.
    Expected: 200 status and email matches test_user."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200, response.text()
    assert response.json()["email"] == test_user["email"]


@pytest.mark.api
def test_users_register_response_does_not_expose_password(api):
    """Goal: verify registration response does not leak password.
    Precondition: none.
    Expected: 201 status and no 'password' key in JSON response."""
    response = register_user(api, new_email(), strong_password())
    assert response.status == 201, response.text()
    assert "password" not in response.json()

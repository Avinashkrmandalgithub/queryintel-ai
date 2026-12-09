import os
import secrets
import time

from uuid import uuid4

import httpx
import jwt
import pytest

from app.core.config import get_settings


BASE_URL = "http://127.0.0.1:8000/api/v1"


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_SECURITY_TESTS") != "1",
    reason="Live API security tests are disabled",
)


@pytest.fixture(scope="module")
def client():

    with httpx.Client(
        base_url=BASE_URL,
        timeout=20.0,
        trust_env=False,
    ) as session:

        yield session


def authorization(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def create_test_user(client, label):

    email = (
        f"security-{label}-{uuid4().hex[:12]}"
        "@example.com"
    )

    password = secrets.token_urlsafe(24)

    response = client.post(
        "/auth/register",
        json={
            "name": f"Security Test {label}",
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login.status_code == 200

    return {
        "email": email,
        "password": password,
        "token": login.json()["access_token"],
    }


@pytest.fixture(scope="module")
def users(client):

    return {
        "owner": create_test_user(client, "Owner"),
        "other": create_test_user(client, "Other"),
    }


@pytest.fixture(scope="module")
def owner_session(client, users):

    headers = authorization(
        users["owner"]["token"]
    )

    response = client.post(
        "/sessions",
        headers=headers,
        json={
            "title": "Security Integration Test"
        },
    )

    assert response.status_code == 201

    session_id = response.json()["id"]

    yield session_id

    # Remove test conversation from active history
    client.delete(
        f"/sessions/{session_id}",
        headers=headers,
    )


# ----------------------------------------
# Authentication tests
# ----------------------------------------

@pytest.mark.parametrize(
    "path",
    [
        "/auth/me",
        "/sessions",
        "/dashboard/overview",
    ],
)
def test_unauthenticated_access(client, path):

    response = client.get(path)

    assert response.status_code == 401


def test_invalid_login(client, users):

    response = client.post(
        "/auth/login",
        json={
            "email": users["owner"]["email"],
            "password": secrets.token_urlsafe(24),
        },
    )

    assert response.status_code == 401


def test_valid_token(client, users):

    response = client.get(
        "/auth/me",
        headers=authorization(
            users["owner"]["token"]
        ),
    )

    assert response.status_code == 200
    assert response.json()["role"] == "analyst"


def test_tampered_token(client, users):

    token = users["owner"]["token"]

    header, payload, signature = token.split(".")

    replacement = (
        "A" if signature[0] != "A" else "B"
    )

    modified_signature = (
        replacement + signature[1:]
    )

    tampered_token = (
        f"{header}.{payload}.{modified_signature}"
    )

    response = client.get(
        "/auth/me",
        headers=authorization(tampered_token),
    )

    assert response.status_code == 401


def test_expired_token(client, users):

    settings = get_settings()

    claims = jwt.decode(
        users["owner"]["token"],
        options={
            "verify_signature": False
        },
    )

    now = int(time.time())

    claims["iat"] = now - 3600
    claims["exp"] = now - 600

    expired_token = jwt.encode(
        claims,
        settings.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )

    response = client.get(
        "/auth/me",
        headers=authorization(expired_token),
    )

    assert response.status_code == 401


def test_analyst_cannot_access_admin(client, users):

    response = client.get(
        "/auth/admin-check",
        headers=authorization(
            users["owner"]["token"]
        ),
    )

    assert response.status_code == 403


# ----------------------------------------
# Conversation ownership tests
# ----------------------------------------

def test_owner_can_access_history(
    client,
    users,
    owner_session,
):

    response = client.get(
        f"/sessions/{owner_session}/history",
        headers=authorization(
            users["owner"]["token"]
        ),
    )

    assert response.status_code == 200


def test_other_user_cannot_list_owner_session(
    client,
    users,
    owner_session,
):

    response = client.get(
        "/sessions",
        headers=authorization(
            users["other"]["token"]
        ),
    )

    assert response.status_code == 200

    session_ids = {
        item["id"]
        for item in response.json()
    }

    assert owner_session not in session_ids


@pytest.mark.parametrize(
    "method,suffix,payload",
    [
        ("GET", "/history", None),

        (
            "PATCH",
            "",
            {
                "title": "Unauthorized rename"
            },
        ),

        ("DELETE", "", None),

        (
            "POST",
            "/ask",
            {
                "question": (
                    "Which is our best-performing product?"
                )
            },
        ),
    ],
)
def test_cross_user_access_denied(
    client,
    users,
    owner_session,
    method,
    suffix,
    payload,
):

    options = {
        "headers": authorization(
            users["other"]["token"]
        )
    }

    if payload is not None:
        options["json"] = payload

    response = client.request(
        method,
        f"/sessions/{owner_session}{suffix}",
        **options,
    )

    assert response.status_code == 404


def test_owner_can_rename_session(
    client,
    users,
    owner_session,
):

    response = client.patch(
        f"/sessions/{owner_session}",
        headers=authorization(
            users["owner"]["token"]
        ),
        json={
            "title": "Renamed Security Test"
        },
    )

    assert response.status_code == 200

    assert (
        response.json()["title"]
        == "Renamed Security Test"
    )



def test_deleted_session_is_inaccessible(
    client,
    users,
):

    headers = authorization(
        users["owner"]["token"]
    )

    # Create test conversation
    created = client.post(
        "/sessions",
        headers=headers,
        json={
            "title": "Temporary Delete Test"
        },
    )

    assert created.status_code == 201

    session_id = created.json()["id"]

    # Create a history record using deterministic clarification
    # This should not require a Gemini API call.
    query = client.post(
        f"/sessions/{session_id}/ask",
        headers=headers,
        json={
            "question": (
                "Which is our best-performing product?"
            )
        },
    )

    assert query.status_code == 200

    assert (
        query.json()["status"]
        == "clarification_required"
    )

    # Verify history exists before deletion
    history_before_delete = client.get(
        f"/sessions/{session_id}/history",
        headers=headers,
    )

    assert history_before_delete.status_code == 200
    assert len(history_before_delete.json()) > 0

    # Soft-delete the conversation
    deleted = client.delete(
        f"/sessions/{session_id}",
        headers=headers,
    )

    assert deleted.status_code == 204

    # Deleted conversation history must be inaccessible
    history = client.get(
        f"/sessions/{session_id}/history",
        headers=headers,
    )

    assert history.status_code == 404

    # Deleted conversation cannot be renamed
    renamed = client.patch(
        f"/sessions/{session_id}",
        headers=headers,
        json={
            "title": "Restore Deleted Session"
        },
    )

    assert renamed.status_code == 404

    # Deleted conversation must not appear in listing
    listing = client.get(
        "/sessions",
        headers=headers,
    )

    assert listing.status_code == 200

    assert session_id not in {
        item["id"]
        for item in listing.json()
    }

    # Deleted conversation cannot execute new queries
    ask = client.post(
        f"/sessions/{session_id}/ask",
        headers=headers,
        json={
            "question": (
                "Which is our best-performing product?"
            )
        },
    )

    assert ask.status_code == 404

    # Repeated deletion must be rejected
    repeated_delete = client.delete(
        f"/sessions/{session_id}",
        headers=headers,
    )

    assert repeated_delete.status_code == 404

def test_deleted_session_is_inaccessible(
    client,
    users,
):

    headers = authorization(
        users["owner"]["token"]
    )

    created = client.post(
        "/sessions",
        headers=headers,
        json={
            "title": "Temporary Delete Test"
        },
    )

    assert created.status_code == 201

    session_id = created.json()["id"]

    deleted = client.delete(
        f"/sessions/{session_id}",
        headers=headers,
    )

    assert deleted.status_code == 204

    history = client.get(
        f"/sessions/{session_id}/history",
        headers=headers,
    )

    assert history.status_code == 404

    renamed = client.patch(
        f"/sessions/{session_id}",
        headers=headers,
        json={
            "title": "Restore Deleted Session"
        },
    )

    assert renamed.status_code == 404

    listing = client.get(
        "/sessions",
        headers=headers,
    )

    assert listing.status_code == 200

    assert session_id not in {
        item["id"]
        for item in listing.json()
    }


# ----------------------------------------
# Profile security tests
# ----------------------------------------

def test_profile_update(client, users):

    response = client.patch(
        "/auth/me",
        headers=authorization(
            users["owner"]["token"]
        ),
        json={
            "name": "Updated Security User"
        },
    )

    assert response.status_code == 200

    assert (
        response.json()["name"]
        == "Updated Security User"
    )


def test_profile_role_escalation_denied(
    client,
    users,
):

    response = client.patch(
        "/auth/me",
        headers=authorization(
            users["owner"]["token"]
        ),
        json={
            "name": "Security User",
            "role": "admin",
        },
    )

    assert response.status_code == 422


# ----------------------------------------
# Browser cookie authentication
# ----------------------------------------

def test_cookie_authentication_and_logout(users):

    user = users["owner"]

    browser_headers = {
        "X-QueryIntel-Client": "browser"
    }

    with httpx.Client(
        base_url=BASE_URL,
        timeout=20.0,
        trust_env=False,
    ) as browser:

        login = browser.post(
            "/auth/browser-login",
            headers=browser_headers,
            json={
                "email": user["email"],
                "password": user["password"],
            },
        )

        assert login.status_code == 200

        cookie = login.headers.get(
            "set-cookie", ""
        ).lower()

        assert "queryintel_access=" in cookie
        assert "httponly" in cookie
        assert "samesite=strict" in cookie

        # JWT should not be exposed in browser login JSON
        assert "access_token" not in login.json()

        authenticated = browser.get(
            "/auth/me",
            headers=browser_headers,
        )

        assert authenticated.status_code == 200

        # Cookie-authenticated requests require
        # the expected browser request header.
        missing_header = browser.get(
            "/auth/me",
        )

        assert missing_header.status_code == 401

        logout = browser.post(
            "/auth/logout",
            headers=browser_headers,
        )

        assert logout.status_code == 200

        after_logout = browser.get(
            "/auth/me",
            headers=browser_headers,
        )

        assert after_logout.status_code == 401

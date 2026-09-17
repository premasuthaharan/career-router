import httpx
import pytest
from fastapi import HTTPException

import app.auth as auth
from app.auth import AuthUser, current_user, is_admin, require_admin, require_user


@pytest.fixture(autouse=True)
def supabase_env(monkeypatch):
    # Isolate from whatever's in backend/.env — these tests only care about
    # explicitly-set env vars, not the developer's real Supabase config.
    monkeypatch.setattr(auth, "load_dotenv", lambda: None)
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "service-role-key")


def test_current_user_none_without_bearer_header():
    assert current_user(None) is None
    assert current_user("not-a-bearer-token") is None
    assert current_user("Bearer ") is None


def test_current_user_returns_none_when_supabase_rejects_token(monkeypatch):
    def fake_get(url, headers=None, timeout=None):
        return httpx.Response(401, json={"error": "invalid token"})

    monkeypatch.setattr(httpx, "get", fake_get)
    assert current_user("Bearer bad-token") is None


def test_current_user_parses_supabase_response(monkeypatch):
    def fake_get(url, headers=None, timeout=None):
        assert url == "https://example.supabase.co/auth/v1/user"
        assert headers["Authorization"] == "Bearer good-token"
        assert headers["apikey"] == "service-role-key"
        return httpx.Response(200, json={"id": "user-123", "email": "a@example.com"})

    monkeypatch.setattr(httpx, "get", fake_get)
    user = current_user("Bearer good-token")
    assert user == AuthUser(id="user-123", email="a@example.com")


def test_current_user_none_on_network_error(monkeypatch):
    def fake_get(url, headers=None, timeout=None):
        raise httpx.ConnectError("boom")

    monkeypatch.setattr(httpx, "get", fake_get)
    assert current_user("Bearer good-token") is None


def test_is_admin_checks_allowlist(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAILS", "admin@example.com, other@example.com")
    assert is_admin(AuthUser(id="1", email="admin@example.com"))
    assert is_admin(AuthUser(id="1", email="Other@Example.com"))  # case-insensitive
    assert not is_admin(AuthUser(id="1", email="nobody@example.com"))
    assert not is_admin(AuthUser(id="1", email=None))


def test_is_admin_false_when_allowlist_unset(monkeypatch):
    monkeypatch.delenv("ADMIN_EMAILS", raising=False)
    assert not is_admin(AuthUser(id="1", email="anyone@example.com"))


def test_require_user_raises_401_without_a_valid_token():
    with pytest.raises(HTTPException) as exc_info:
        require_user(None)
    assert exc_info.value.status_code == 401


def test_require_admin_raises_403_for_signed_in_non_admin(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAILS", "admin@example.com")

    def fake_get(url, headers=None, timeout=None):
        return httpx.Response(200, json={"id": "user-123", "email": "not-admin@example.com"})

    monkeypatch.setattr(httpx, "get", fake_get)

    with pytest.raises(HTTPException) as exc_info:
        require_admin("Bearer good-token")
    assert exc_info.value.status_code == 403


def test_require_admin_passes_for_allowlisted_email(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAILS", "admin@example.com")

    def fake_get(url, headers=None, timeout=None):
        return httpx.Response(200, json={"id": "user-123", "email": "admin@example.com"})

    monkeypatch.setattr(httpx, "get", fake_get)

    user = require_admin("Bearer good-token")
    assert user.email == "admin@example.com"

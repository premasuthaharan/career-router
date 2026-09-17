"""Auth for R9 (sign-in) and R9a (admin gate). No JWT library or secret of our own:
we hand the caller's bearer token straight to Supabase's own /auth/v1/user endpoint
and trust its answer. Reuses SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY, both already
in backend/.env for the Postgres-backed stores (see app/store.py).
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import httpx
from dotenv import load_dotenv
from fastapi import Header, HTTPException


@dataclass(frozen=True)
class AuthUser:
    id: str
    email: str | None


def _supabase_config() -> tuple[str, str] | None:
    load_dotenv()
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        return None
    return url, key


def current_user(authorization: str | None) -> AuthUser | None:
    """Verifies a `Bearer <token>` Authorization header against Supabase Auth.
    Returns None for a missing header, a malformed header, or a token Supabase
    rejects — callers decide whether that's an error (require_user/require_admin)
    or just "signed out" (optional lookups)."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        return None

    config = _supabase_config()
    if config is None:
        return None
    url, service_role_key = config

    try:
        response = httpx.get(
            f"{url}/auth/v1/user",
            headers={"Authorization": f"Bearer {token}", "apikey": service_role_key},
            timeout=5.0,
        )
    except httpx.HTTPError:
        return None

    if response.status_code != 200:
        return None

    body = response.json()
    user_id = body.get("id")
    if not user_id:
        return None
    return AuthUser(id=user_id, email=body.get("email"))


def is_admin(user: AuthUser) -> bool:
    """ADMIN_EMAILS is a comma-separated allowlist (backend/.env) — R9a's "admin
    role" without a roles table, per the plan's chosen scope."""
    load_dotenv()
    allowlist = os.environ.get("ADMIN_EMAILS", "")
    admin_emails = {e.strip().lower() for e in allowlist.split(",") if e.strip()}
    return bool(user.email) and user.email.lower() in admin_emails


def get_current_user(authorization: str | None = Header(default=None)) -> AuthUser | None:
    """FastAPI dependency: optional auth. Use directly where "signed in vs not"
    changes behavior but isn't required (none yet; kept for symmetry with
    require_user/require_admin)."""
    return current_user(authorization)


def require_user(authorization: str | None = Header(default=None)) -> AuthUser:
    user = current_user(authorization)
    if user is None:
        raise HTTPException(status_code=401, detail="Sign-in required")
    return user


def require_admin(authorization: str | None = Header(default=None)) -> AuthUser:
    user = require_user(authorization)
    if not is_admin(user):
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

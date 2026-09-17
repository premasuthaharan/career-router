"""Profile persistence against the `profiles` table (docs/spec.md:195-207).
`ProfileStore` is the seam: `InMemoryProfileStore` is for local dev/tests (profiles
vanish on restart); `PostgresProfileStore` talks to Supabase via DATABASE_URL.
"""

from __future__ import annotations

import os
import uuid
from typing import Protocol

import psycopg
from dotenv import load_dotenv

from app.matching import Profile


class ProfileStore(Protocol):
    def create(self, profile: Profile) -> str: ...
    def get(self, profile_id: str) -> Profile | None: ...


class InMemoryProfileStore:
    def __init__(self) -> None:
        self._profiles: dict[str, Profile] = {}

    def create(self, profile: Profile) -> str:
        profile_id = str(uuid.uuid4())
        self._profiles[profile_id] = profile
        return profile_id

    def get(self, profile_id: str) -> Profile | None:
        return self._profiles.get(profile_id)


class PostgresProfileStore:
    """Backed by Supabase Postgres. Opens a short-lived connection per call rather than
    pooling itself — the connection string points at Supabase's own pooler (see
    backend/.env), which already handles pooling on the server side.
    """

    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    def create(self, profile: Profile) -> str:
        with psycopg.connect(self._database_url) as conn:
            row = conn.execute(
                """
                insert into profiles
                    (persona, seniority, skills, target_track, country,
                     needs_visa, remote_only, paid_only, commitment)
                values (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                returning id
                """,
                (
                    profile.persona,
                    profile.seniority,
                    list(profile.skills),
                    profile.target_track,
                    profile.country,
                    profile.needs_visa,
                    profile.remote_only,
                    profile.paid_only,
                    profile.commitment,
                ),
            ).fetchone()
            return str(row[0])

    def get(self, profile_id: str) -> Profile | None:
        try:
            pg_id = uuid.UUID(profile_id)
        except ValueError:
            return None

        with psycopg.connect(self._database_url) as conn:
            row = conn.execute(
                """
                select persona, seniority, skills, target_track, country,
                       needs_visa, remote_only, paid_only, commitment
                from profiles
                where id = %s
                """,
                (pg_id,),
            ).fetchone()

        if row is None:
            return None

        persona, seniority, skills, target_track, country, needs_visa, remote_only, paid_only, commitment = row
        return Profile(
            persona=persona,
            seniority=seniority,
            skills=frozenset(skills or []),
            target_track=target_track,
            country=country,
            needs_visa=bool(needs_visa),
            remote_only=bool(remote_only),
            paid_only=bool(paid_only),
            commitment=commitment,
        )


def profile_store_from_env() -> ProfileStore:
    """DATABASE_URL set -> Postgres-backed store; otherwise in-memory (local dev/tests
    without Supabase credentials)."""
    load_dotenv()
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return PostgresProfileStore(database_url)
    return InMemoryProfileStore()

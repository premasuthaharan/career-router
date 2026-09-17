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

    def claim(self, profile_id: str, user_id: str) -> bool:
        """R9: attaches an anonymously-created profile to a signed-in user, so it
        survives past the browser session. Only takes effect if the profile is
        currently unclaimed — returns whether it claimed the profile."""
        ...

    def list_by_user(self, user_id: str) -> list[tuple[str, Profile]]:
        """(profile_id, Profile) pairs owned by this user — used by GET /me/saved
        to resolve which profiles' saved interactions to look up."""
        ...


class InMemoryProfileStore:
    def __init__(self) -> None:
        self._profiles: dict[str, Profile] = {}
        self._owners: dict[str, str] = {}  # profile_id -> user_id

    def create(self, profile: Profile) -> str:
        profile_id = str(uuid.uuid4())
        self._profiles[profile_id] = profile
        return profile_id

    def get(self, profile_id: str) -> Profile | None:
        return self._profiles.get(profile_id)

    def claim(self, profile_id: str, user_id: str) -> bool:
        if profile_id not in self._profiles or profile_id in self._owners:
            return False
        self._owners[profile_id] = user_id
        return True

    def list_by_user(self, user_id: str) -> list[tuple[str, Profile]]:
        return [
            (pid, self._profiles[pid])
            for pid, owner in self._owners.items()
            if owner == user_id and pid in self._profiles
        ]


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

    def claim(self, profile_id: str, user_id: str) -> bool:
        try:
            pg_id = uuid.UUID(profile_id)
            pg_user_id = uuid.UUID(user_id)
        except ValueError:
            return False

        with psycopg.connect(self._database_url) as conn:
            row = conn.execute(
                """
                update profiles set user_id = %s
                where id = %s and user_id is null
                returning id
                """,
                (pg_user_id, pg_id),
            ).fetchone()
            conn.commit()
        return row is not None

    def list_by_user(self, user_id: str) -> list[tuple[str, Profile]]:
        try:
            pg_user_id = uuid.UUID(user_id)
        except ValueError:
            return []

        with psycopg.connect(self._database_url) as conn:
            rows = conn.execute(
                """
                select id, persona, seniority, skills, target_track, country,
                       needs_visa, remote_only, paid_only, commitment
                from profiles
                where user_id = %s
                """,
                (pg_user_id,),
            ).fetchall()

        results: list[tuple[str, Profile]] = []
        for row in rows:
            (
                pid,
                persona,
                seniority,
                skills,
                target_track,
                country,
                needs_visa,
                remote_only,
                paid_only,
                commitment,
            ) = row
            results.append(
                (
                    str(pid),
                    Profile(
                        persona=persona,
                        seniority=seniority,
                        skills=frozenset(skills or []),
                        target_track=target_track,
                        country=country,
                        needs_visa=bool(needs_visa),
                        remote_only=bool(remote_only),
                        paid_only=bool(paid_only),
                        commitment=commitment,
                    ),
                )
            )
        return results


def profile_store_from_env() -> ProfileStore:
    """DATABASE_URL set -> Postgres-backed store; otherwise in-memory (local dev/tests
    without Supabase credentials)."""
    load_dotenv()
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return PostgresProfileStore(database_url)
    return InMemoryProfileStore()

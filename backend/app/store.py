"""Profile persistence. In-memory only, for local dev and tests — profiles vanish on
restart, which is fine until this is swapped for a Postgres-backed implementation
against the `profiles` table (docs/spec.md:195-207) once Supabase credentials are
wired in. `ProfileStore` is the seam: implement it against Supabase without touching
main.py.
"""

from __future__ import annotations

import uuid
from typing import Protocol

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

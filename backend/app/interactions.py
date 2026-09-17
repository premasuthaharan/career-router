"""Interaction persistence against the `interactions` table (docs/spec.md:236-240, R7).

`opportunity_source_url` (not a DB row id) is the key: v0 has no ingestion pipeline
(R4's daily ingest is skipped by design), so `opportunities` is never populated —
the catalog loads straight from YAML at request time (app/catalog.py), keyed by
source_url. `InteractionStore` follows the same seam as `ProfileStore`
(app/store.py): in-memory for local dev/tests, Postgres for Supabase.
"""

from __future__ import annotations

import os
import uuid
from collections import Counter
from typing import Protocol

import psycopg
from dotenv import load_dotenv


class InteractionStore(Protocol):
    def create(
        self, *, profile_id: str, opportunity_source_url: str, kind: str, reason: str | None
    ) -> None: ...

    def not_relevant_source_urls(self, profile_id: str) -> set[str]:
        """Opportunities this profile has already dismissed — matching.py's caller
        filters these out before match() (see app/matching.py's module docstring)."""
        ...

    def not_relevant_counts(self) -> Counter[str]:
        """opportunity_source_url -> number of not_relevant flags, across all
        profiles. Real signal for the admin review queue (R8)."""
        ...


class InMemoryInteractionStore:
    def __init__(self) -> None:
        self._rows: list[tuple[str, str, str, str | None]] = []  # profile, url, kind, reason

    def create(
        self, *, profile_id: str, opportunity_source_url: str, kind: str, reason: str | None
    ) -> None:
        self._rows.append((profile_id, opportunity_source_url, kind, reason))

    def not_relevant_source_urls(self, profile_id: str) -> set[str]:
        return {
            url
            for pid, url, kind, _ in self._rows
            if pid == profile_id and kind == "not_relevant"
        }

    def not_relevant_counts(self) -> Counter[str]:
        return Counter(
            url for _, url, kind, _ in self._rows if kind == "not_relevant"
        )


class PostgresInteractionStore:
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    def create(
        self, *, profile_id: str, opportunity_source_url: str, kind: str, reason: str | None
    ) -> None:
        with psycopg.connect(self._database_url) as conn:
            conn.execute(
                """
                insert into interactions (profile_id, opportunity_source_url, kind, reason)
                values (%s, %s, %s, %s)
                """,
                (uuid.UUID(profile_id), opportunity_source_url, kind, reason),
            )
            conn.commit()

    def not_relevant_source_urls(self, profile_id: str) -> set[str]:
        try:
            pg_id = uuid.UUID(profile_id)
        except ValueError:
            return set()

        with psycopg.connect(self._database_url) as conn:
            rows = conn.execute(
                """
                select distinct opportunity_source_url from interactions
                where profile_id = %s and kind = 'not_relevant'
                """,
                (pg_id,),
            ).fetchall()
        return {r[0] for r in rows}

    def not_relevant_counts(self) -> Counter[str]:
        with psycopg.connect(self._database_url) as conn:
            rows = conn.execute(
                """
                select opportunity_source_url, count(*) from interactions
                where kind = 'not_relevant'
                group by opportunity_source_url
                """
            ).fetchall()
        return Counter({url: count for url, count in rows})


def interaction_store_from_env() -> InteractionStore:
    """DATABASE_URL set -> Postgres-backed store; otherwise in-memory (mirrors
    app/store.py's profile_store_from_env)."""
    load_dotenv()
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return PostgresInteractionStore(database_url)
    return InMemoryInteractionStore()

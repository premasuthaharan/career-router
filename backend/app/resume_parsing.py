"""R10: pasted-resume -> best-effort structured draft. First per-request, per-user
LLM call in this codebase (contrast with listing normalization and match reasons,
which run once per listing / batched-and-cached — see docs/spec.md and CLAUDE.md's
"Conventions"). The resume text itself is never persisted anywhere: it's used for
a single Claude call and discarded (CLAUDE.md's Privacy rule).

Mirrors the Protocol-based seam already used for ProfileStore/InteractionStore
(app/store.py, app/interactions.py) so the real Claude call is swappable for a
fake in tests.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Protocol

import anthropic
from dotenv import load_dotenv
from fastapi import HTTPException

from app.catalog import V0_PERSONAS, load_skill_vocab

MODEL = "claude-haiku-4-5-20251001"  # structured extraction, not deep reasoning;
# a new per-request cost the spec's existing $50/month LLM budget didn't
# originally account for (that budget assumes cached, once-per-listing work).

MIN_YEARS_EXPERIENCE = 0
MAX_YEARS_EXPERIENCE = 50


@dataclass(frozen=True)
class ParsedProfile:
    persona: str | None
    years_experience: int | None
    skills: tuple[str, ...]


class ResumeParseError(Exception):
    """Raised when Claude's response can't be turned into a ParsedProfile at all
    (network error, non-JSON response) — as opposed to a partially-unusable
    response, which is validated away field-by-field instead of failing outright."""


class ResumeParser(Protocol):
    def parse(self, resume_text: str) -> ParsedProfile: ...


def _build_prompt(resume_text: str) -> str:
    personas = ", ".join(sorted(V0_PERSONAS))
    skills = ", ".join(sorted(load_skill_vocab()))
    return (
        "You extract structured career data from a pasted resume. Respond with ONLY "
        "a single JSON object, no other text, matching this shape:\n"
        '{"persona": string or null, "years_experience": integer or null, '
        '"skills": array of strings}\n\n'
        f"persona must be exactly one of: {personas}. If none clearly fits, use null.\n"
        f"skills must only contain ids from this list: {skills}. Omit any skill not "
        "clearly evidenced in the resume, and never invent an id outside this list.\n"
        "years_experience is the person's total years of relevant professional "
        "experience, as an integer. Use null if it can't be estimated.\n\n"
        f"Resume:\n{resume_text}"
    )


def _clamp_years(value: object) -> int | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    years = int(value)
    if years < MIN_YEARS_EXPERIENCE or years > MAX_YEARS_EXPERIENCE:
        return None
    return years


class ClaudeResumeParser:
    """Real implementation: one Claude call, JSON-only response, validated against
    the controlled vocab before returning."""

    def __init__(self, client: anthropic.Anthropic) -> None:
        self._client = client

    def parse(self, resume_text: str) -> ParsedProfile:
        try:
            response = self._client.messages.create(
                model=MODEL,
                max_tokens=1024,
                messages=[{"role": "user", "content": _build_prompt(resume_text)}],
            )
            raw_text = response.content[0].text
            data = json.loads(raw_text)
        except (anthropic.APIError, json.JSONDecodeError, KeyError, IndexError, AttributeError) as exc:
            raise ResumeParseError(str(exc)) from exc

        persona = data.get("persona")
        if persona not in V0_PERSONAS:
            persona = None

        vocab = load_skill_vocab()
        skills = tuple(s for s in data.get("skills") or [] if s in vocab)

        return ParsedProfile(
            persona=persona,
            years_experience=_clamp_years(data.get("years_experience")),
            skills=skills,
        )


def get_resume_parser() -> ResumeParser:
    """Called per-request (not at import time) so a missing API key doesn't crash
    the app — mirrors app/auth.py's _supabase_config() returning None when unset
    instead of failing at import."""
    load_dotenv()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Resume parsing is not configured")
    return ClaudeResumeParser(anthropic.Anthropic(api_key=api_key))

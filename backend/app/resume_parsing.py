"""R10: pasted-resume -> best-effort structured draft, via deterministic keyword
matching against the same controlled vocabularies used everywhere else in this
app (app/catalog.py) — no LLM call for v0/v1. See docs/spec.md's R10b for the
deferred LLM-assisted follow-up, which targets exactly the fields keyword
matching handles poorly (persona inference, experience estimation), once real
usage shows where this falls short.

The resume text itself is never persisted anywhere — discarded once parse()
returns (CLAUDE.md's Privacy rule).

Mirrors the Protocol-based seam already used for ProfileStore/InteractionStore
(app/store.py, app/interactions.py) so this deterministic implementation is
swappable for R10b's LLM-assisted one later, and for a fake in tests.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.catalog import load_skills

MIN_YEARS_EXPERIENCE = 0
MAX_YEARS_EXPERIENCE = 50

# Extra phrases, beyond a skill's own label, worth matching verbatim in resume
# text — abbreviations or common phrasing unlikely to literally repeat the label
# (catalog/skills.yaml).
SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "ml_research": ("machine learning research",),
    "ml_engineering": ("machine learning engineering", "ml engineer"),
    "alignment_theory": ("ai alignment", "alignment research"),
    "evals": ("model evaluation", "llm evals"),
    "red_teaming": ("red teaming",),
    "reinforcement_learning": ("rl",),
    "nlp": ("natural language processing",),
    "math_theory": ("math",),
    "infosec": ("cybersecurity", "information security"),
    "cloud_infra": ("aws", "gcp", "azure", "cloud computing"),
    "policy_writing": ("policy brief", "policy memo"),
    "legislative_process": ("legislation",),
    "project_mgmt": ("project manager",),
    "program_mgmt": ("program manager",),
    "teaching": ("teaching assistant",),
}

# Checked in order; first persona with a matching phrase wins. Order matters:
# "graduate student" phrasing is a stronger, more specific signal than the
# undergraduate/generic-engineer phrases below it.
PERSONA_PHRASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "grad_student",
        (
            "phd candidate",
            "phd student",
            "ph.d. candidate",
            "ph.d. student",
            "doctoral student",
            "graduate student",
            "master's student",
            "msc student",
            "graduate research assistant",
        ),
    ),
    (
        "undergraduate",
        ("undergraduate", "undergrad", "bachelor's student", "bs candidate"),
    ),
    (
        "policy_professional",
        (
            "policy analyst",
            "policy advisor",
            "policy associate",
            "government affairs",
            "legislative aide",
            "congressional staffer",
            "think tank",
        ),
    ),
    (
        "swe_ml_engineer",
        (
            "software engineer",
            "ml engineer",
            "machine learning engineer",
            "backend engineer",
            "data engineer",
            "research engineer",
        ),
    ),
)

_YEARS_OF_EXPERIENCE_RE = re.compile(
    r"(\d{1,2})\+?\s*years?\s*(?:of\s+)?(?:experience|exp\b)", re.IGNORECASE
)
_FOUR_DIGIT_YEAR_RE = re.compile(r"\b(19[5-9]\d|20[0-4]\d)\b")


@dataclass(frozen=True)
class ParsedProfile:
    persona: str | None
    years_experience: int | None
    skills: tuple[str, ...]


class ResumeParser(Protocol):
    def parse(self, resume_text: str) -> ParsedProfile: ...


def _clamp_years(years: int) -> int | None:
    if years < MIN_YEARS_EXPERIENCE or years > MAX_YEARS_EXPERIENCE:
        return None
    return years


def _extract_years_experience(text: str, *, today: date) -> int | None:
    explicit = [int(m.group(1)) for m in _YEARS_OF_EXPERIENCE_RE.finditer(text)]
    if explicit:
        return _clamp_years(max(explicit))

    years_mentioned = [int(m.group(1)) for m in _FOUR_DIGIT_YEAR_RE.finditer(text)]
    if not years_mentioned:
        return None
    return _clamp_years(today.year - min(years_mentioned))


def _extract_persona(text: str) -> str | None:
    lowered = text.lower()
    for persona, phrases in PERSONA_PHRASES:
        if any(phrase in lowered for phrase in phrases):
            return persona
    return None


def _extract_skills(text: str) -> tuple[str, ...]:
    lowered = text.lower()
    matched = []
    for skill in load_skills():
        phrases = (skill.label.lower(), *SKILL_ALIASES.get(skill.id, ()))
        if any(re.search(rf"\b{re.escape(phrase)}\b", lowered) for phrase in phrases):
            matched.append(skill.id)
    return tuple(matched)


class KeywordResumeParser:
    """Deterministic v0/v1 implementation: substring/keyword matching against
    the same controlled vocabularies used everywhere else in the app. No network
    call, nothing to configure, nothing that can fail — a resume with no
    recognizable keywords just comes back mostly-empty for the user to fill in
    by hand, same as if they'd skipped pasting a CV at all."""

    def parse(self, resume_text: str) -> ParsedProfile:
        return ParsedProfile(
            persona=_extract_persona(resume_text),
            years_experience=_extract_years_experience(resume_text, today=date.today()),
            skills=_extract_skills(resume_text),
        )


def get_resume_parser() -> ResumeParser:
    """FastAPI dependency — kept as a swappable seam (mirrors ProfileStore /
    InteractionStore) for R10b's deferred LLM-assisted parser, and so tests can
    inject a fake without exercising the real matcher."""
    return KeywordResumeParser()

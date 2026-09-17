"""Loaders for the hand-curated YAML catalog (../catalog). See catalog/README.md —
edits go through pull requests there, never written by the app at runtime
(docs/spec.md:249-250)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

CATALOG_DIR = Path(__file__).resolve().parents[2] / "catalog"


@dataclass(frozen=True)
class Opportunity:
    """Mirrors the `opportunities` table (docs/spec.md:209-226)."""

    id: str  # source_url, unique per spec
    source: str
    source_url: str
    title: str
    org: str
    type: str
    tracks: tuple[str, ...]
    seniority_min: int | None
    seniority_max: int | None
    required_skills: tuple[str, ...]
    nice_skills: tuple[str, ...]
    location: str | None
    remote: bool | None
    visa_sponsorship: bool | None
    paid: bool | None
    deadline: date | None
    recurring: bool
    cycle_window: str | None
    is_bridge: bool
    description: str | None
    status: str
    last_verified: date | None


@dataclass(frozen=True)
class Stage:
    name: str
    duration: str | None
    actions: tuple[tuple[str, str | None], ...]  # (text, resource_url)


@dataclass(frozen=True)
class Roadmap:
    """Mirrors the `roadmaps` table (docs/spec.md:228-234)."""

    persona: str
    track: str
    version: int
    typical_skills: tuple[str, ...]
    stages: tuple[Stage, ...]


V0_PERSONAS = {"undergraduate", "grad_student", "swe_ml_engineer", "policy_professional"}
V0_TRACKS = {"technical_research", "lab_safety", "governance"}


def _as_date(value: str | date | None) -> date | None:
    """YAML auto-parses unquoted YYYY-MM-DD as date, but quoted values (as used in
    catalog/programs/*.yaml) stay strings — normalize either form."""
    if value is None or isinstance(value, date):
        return value
    return date.fromisoformat(value)


def _load_yaml_entries(directory: Path) -> list[dict]:
    """Every *.yaml file except ones starting with `_` (those are templates —
    see catalog/README.md)."""
    entries = []
    for path in sorted(directory.glob("*.yaml")):
        if path.stem.startswith("_"):
            continue
        raw = yaml.safe_load(path.read_text())
        raw["_source_file"] = path.name
        entries.append(raw)
    return entries


def load_skill_vocab() -> set[str]:
    data = yaml.safe_load((CATALOG_DIR / "skills.yaml").read_text())
    return {skill["id"] for group in data["categories"].values() for skill in group}


def load_skill_categories() -> dict[str, str]:
    """skill id -> its category key in catalog/skills.yaml (e.g. 'ml_and_research')."""
    data = yaml.safe_load((CATALOG_DIR / "skills.yaml").read_text())
    return {
        skill["id"]: category
        for category, group in data["categories"].items()
        for skill in group
    }


@dataclass(frozen=True)
class Skill:
    id: str
    label: str
    category: str


def load_skills() -> list[Skill]:
    """Full vocabulary with labels, for the intake skill picker (R1) — never
    free-text or hardcode this list elsewhere (CLAUDE.md)."""
    data = yaml.safe_load((CATALOG_DIR / "skills.yaml").read_text())
    return [
        Skill(id=skill["id"], label=skill["label"], category=category)
        for category, group in data["categories"].items()
        for skill in group
    ]


def load_programs(*, validate_skills: bool = True) -> list[Opportunity]:
    vocab = load_skill_vocab() if validate_skills else None
    opportunities = []
    for raw in _load_yaml_entries(CATALOG_DIR / "programs"):
        required = tuple(raw.get("required_skills") or [])
        nice = tuple(raw.get("nice_skills") or [])
        if vocab is not None:
            unknown = {s for s in (*required, *nice) if s not in vocab}
            if unknown:
                raise ValueError(
                    f"{raw['_source_file']}: skill(s) {sorted(unknown)} not in "
                    "catalog/skills.yaml"
                )
        opportunities.append(
            Opportunity(
                id=raw["source_url"],
                source=raw["source"],
                source_url=raw["source_url"],
                title=raw["title"],
                org=raw["org"],
                type=raw["type"],
                tracks=tuple(raw.get("tracks") or []),
                seniority_min=raw.get("seniority_min"),
                seniority_max=raw.get("seniority_max"),
                required_skills=required,
                nice_skills=nice,
                location=raw.get("location"),
                remote=raw.get("remote"),
                visa_sponsorship=raw.get("visa_sponsorship"),
                paid=raw.get("paid"),
                deadline=_as_date(raw.get("deadline")),
                recurring=bool(raw.get("recurring", False)),
                cycle_window=raw.get("cycle_window"),
                is_bridge=bool(raw.get("is_bridge", False)),
                description=(raw.get("description") or "").strip() or None,
                status=raw.get("status", "active"),
                last_verified=_as_date(raw.get("last_verified")),
            )
        )
    return opportunities


def load_roadmaps(*, validate_skills: bool = True) -> list[Roadmap]:
    vocab = load_skill_vocab() if validate_skills else None
    roadmaps = []
    seen: set[tuple[str, str]] = set()
    for raw in _load_yaml_entries(CATALOG_DIR / "roadmaps"):
        persona, track = raw["persona"], raw["track"]
        if persona not in V0_PERSONAS:
            raise ValueError(f"{raw['_source_file']}: unknown v0 persona '{persona}'")
        if track not in V0_TRACKS:
            raise ValueError(f"{raw['_source_file']}: unknown v0 track '{track}'")
        if (persona, track) in seen:
            raise ValueError(f"{raw['_source_file']}: duplicate roadmap for {persona}/{track}")
        seen.add((persona, track))

        typical_skills = tuple(raw.get("typical_skills") or [])
        if vocab is not None:
            unknown = {s for s in typical_skills if s not in vocab}
            if unknown:
                raise ValueError(
                    f"{raw['_source_file']}: skill(s) {sorted(unknown)} not in "
                    "catalog/skills.yaml"
                )

        stages = tuple(
            Stage(
                name=stage["name"],
                duration=stage.get("duration"),
                actions=tuple(
                    (action["text"], action.get("resource_url"))
                    for action in stage.get("actions") or []
                ),
            )
            for stage in raw.get("stages") or []
        )

        roadmaps.append(
            Roadmap(
                persona=persona,
                track=track,
                version=raw.get("version", 1),
                typical_skills=typical_skills,
                stages=stages,
            )
        )
    return roadmaps


def roadmaps_by_persona_track(*, validate_skills: bool = True) -> dict[tuple[str, str], Roadmap]:
    return {(r.persona, r.track): r for r in load_roadmaps(validate_skills=validate_skills)}

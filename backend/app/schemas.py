"""Request/response models for the API surface in docs/spec.md:385-396. v0 only wires
up POST /profiles and GET /paths/{profile_id} (R1, R2, R3); the rest are P1/P2."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ProfileCreateRequest(BaseModel):
    persona: str
    years_experience: int | None = None
    skills: list[str] = Field(default_factory=list)
    target_track: str
    country: str | None = None
    needs_visa: bool = False
    remote_only: bool = False
    paid_only: bool = False
    commitment: str | None = None  # full_switch | exploring
    seniority_override: int | None = None  # seniority is "derived, user-editable"


class ProfileCreateResponse(BaseModel):
    profile_id: str


class SkillOut(BaseModel):
    id: str
    label: str
    category: str


class SkillGapOut(BaseModel):
    skill: str
    status: str  # have | partial | missing


class RoadmapActionOut(BaseModel):
    text: str
    resource_url: str | None


class RoadmapStageOut(BaseModel):
    name: str
    duration: str | None
    actions: list[RoadmapActionOut]


class MatchOut(BaseModel):
    title: str
    org: str
    type: str
    source: str
    source_url: str
    location: str | None
    remote: bool | None
    deadline: str | None
    cycle_window: str | None
    last_verified: str | None
    reason: str
    score: float


class PathResponse(BaseModel):
    profile_id: str
    persona: str
    target_track: str
    seniority: int
    summary: str
    gap_analysis: list[SkillGapOut]
    roadmap_stages: list[RoadmapStageOut]
    opportunities: dict[str, list[MatchOut]]  # apply_now | stretch | later


class InteractionCreateRequest(BaseModel):
    profile_id: str
    opportunity_source_url: str
    kind: Literal["view", "click", "save", "not_relevant", "applied"]
    reason: str | None = None


class CatalogEntryOut(BaseModel):
    """A curated catalog program, for the admin review queue (R8)."""

    source_url: str
    title: str
    org: str
    deadline: str | None
    cycle_window: str | None
    last_verified: str | None


class FlaggedOpportunityOut(CatalogEntryOut):
    not_relevant_count: int


class ClaimProfileResponse(BaseModel):
    """R9: whether this call attached the profile to the signed-in user. False
    means it was already claimed (by this user or someone else) — the caller
    treats either as "fine, move on"."""

    claimed: bool


class AdminOpportunityOut(BaseModel):
    """One catalog program, with the fields needed for the filterable board view
    at /admin/review-all — every field is read-only, sourced straight from
    catalog/*.yaml (CLAUDE.md: edits go through a PR, never this page)."""

    source_url: str
    title: str
    org: str
    type: str
    tracks: list[str]
    seniority_min: int | None
    seniority_max: int | None
    location: str | None
    remote: bool | None
    paid: bool | None
    visa_sponsorship: bool | None
    deadline: str | None
    cycle_window: str | None
    recurring: bool
    is_bridge: bool
    status: str
    last_verified: str | None


class ResumeParseRequest(BaseModel):
    """R10: pasted resume text. Never persisted — used for one Claude call and
    discarded (CLAUDE.md's Privacy rule)."""

    resume_text: str


class ResumeParseResponse(BaseModel):
    persona: str | None
    years_experience: int | None
    skills: list[str]


class FitQuizOptionOut(BaseModel):
    track: str
    text: str


class FitQuizQuestionOut(BaseModel):
    """R14: one question of the "unsure" fit quiz. `options` is deliberately full
    (name, track, text) — the frontend submits an option's `track` value straight
    back as the answer for its question id."""

    id: str
    text: str
    options: list[FitQuizOptionOut]


class FitQuizSubmitRequest(BaseModel):
    answers: dict[str, str]  # question id -> chosen track


class FitQuizResultResponse(BaseModel):
    tracks: list[str]  # tracks tied for the most picks; usually length 1


class ReviewQueueResponse(BaseModel):
    """Reframed for v0's curated-only catalog (no ingestion pipeline, so no
    normalizer confidence scores or link-check failures to show — see
    docs/spec.md's Ingestion section vs. CLAUDE.md's "Recurring programs first").
    Read-only: edits to curated content go through a PR to catalog/*.yaml, not
    this page (CLAUDE.md)."""

    expiring_soon: list[CatalogEntryOut]
    missing_data: list[CatalogEntryOut]
    flagged: list[FlaggedOpportunityOut]

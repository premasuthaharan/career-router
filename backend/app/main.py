"""FastAPI app. v0 wires up what R1-R8 need (docs/spec.md:385-396), reframed for a
curated-only catalog with no ingestion pipeline (see ReviewQueueResponse's
docstring in app/schemas.py). R9 adds sign-in (app/auth.py verifies Supabase
tokens); most endpoints stay anonymous, only claiming a profile, listing saved
opportunities, and the admin review queue require it.
"""

from __future__ import annotations

from datetime import date, timedelta

from fastapi import Depends, FastAPI, HTTPException

from app.auth import AuthUser, require_admin, require_user
from app.catalog import (
    Opportunity,
    V0_TRACKS,
    load_programs,
    load_skill_categories,
    load_skills,
    roadmaps_by_persona_track,
)
from app.fit_quiz import load_fit_quiz_questions, score_quiz
from app.gap_analysis import gap_analysis
from app.intake import derive_seniority
from app.interactions import InteractionStore, interaction_store_from_env
from app.matching import Match, Profile, match
from app.resume_parsing import ResumeParser, get_resume_parser
from app.schemas import (
    AdminOpportunityOut,
    CatalogEntryOut,
    ClaimProfileResponse,
    FitQuizOptionOut,
    FitQuizQuestionOut,
    FitQuizResultResponse,
    FitQuizSubmitRequest,
    FlaggedOpportunityOut,
    InteractionCreateRequest,
    MatchOut,
    PathResponse,
    ProfileCreateRequest,
    ProfileCreateResponse,
    ResumeParseRequest,
    ResumeParseResponse,
    ReviewQueueResponse,
    RoadmapActionOut,
    RoadmapStageOut,
    SkillGapOut,
    SkillOut,
)
from app.store import ProfileStore, profile_store_from_env

app = FastAPI(title="AI Safety Career Router API")

# Postgres-backed when DATABASE_URL is set (backend/.env), in-memory otherwise
# (see app/store.py).
_store: ProfileStore = profile_store_from_env()
_interactions: InteractionStore = interaction_store_from_env()

REVIEW_QUEUE_EXPIRING_SOON_DAYS = 14  # matches OpportunityCard's "urgent" deadline pill


@app.get("/skills", response_model=list[SkillOut])
def get_skills() -> list[SkillOut]:
    return [SkillOut(id=s.id, label=s.label, category=s.category) for s in load_skills()]


@app.get("/fit-quiz", response_model=list[FitQuizQuestionOut])
def get_fit_quiz() -> list[FitQuizQuestionOut]:
    """R14: questions for the "unsure" fit quiz — anonymous, like the rest of
    intake."""
    return [
        FitQuizQuestionOut(
            id=q.id,
            text=q.text,
            options=[FitQuizOptionOut(track=o.track, text=o.text) for o in q.options],
        )
        for q in load_fit_quiz_questions()
    ]


@app.post("/fit-quiz", response_model=FitQuizResultResponse)
def submit_fit_quiz(payload: FitQuizSubmitRequest) -> FitQuizResultResponse:
    question_ids = {q.id for q in load_fit_quiz_questions()}
    if set(payload.answers) != question_ids:
        raise HTTPException(status_code=422, detail="Answer every question, no more, no less")
    if any(track not in V0_TRACKS for track in payload.answers.values()):
        raise HTTPException(status_code=422, detail="Unknown track in answers")
    return FitQuizResultResponse(tracks=score_quiz(payload.answers))


@app.post("/profiles", response_model=ProfileCreateResponse)
def create_profile(payload: ProfileCreateRequest) -> ProfileCreateResponse:
    seniority = payload.seniority_override
    if seniority is None:
        seniority = derive_seniority(payload.persona, payload.years_experience)

    profile = Profile(
        persona=payload.persona,
        seniority=seniority,
        skills=frozenset(payload.skills),
        target_track=payload.target_track,
        country=payload.country,
        needs_visa=payload.needs_visa,
        remote_only=payload.remote_only,
        paid_only=payload.paid_only,
        commitment=payload.commitment,
    )
    profile_id = _store.create(profile)
    return ProfileCreateResponse(profile_id=profile_id)


@app.post("/profiles/parse", response_model=ResumeParseResponse)
def parse_resume(
    payload: ResumeParseRequest, parser: ResumeParser = Depends(get_resume_parser)
) -> ResumeParseResponse:
    """R10: one-shot best-effort extraction from pasted resume text via
    deterministic keyword matching (app/resume_parsing.py) — no LLM call in
    v0/v1; see docs/spec.md's R10b for the deferred LLM-assisted follow-up.
    Anonymous, like the rest of intake — no account needed. The resume text is
    never stored; only the parsed draft is returned, and the caller (frontend)
    pre-fills Step 1's already-editable controls with it."""
    parsed = parser.parse(payload.resume_text)
    return ResumeParseResponse(
        persona=parsed.persona,
        years_experience=parsed.years_experience,
        skills=list(parsed.skills),
    )


def _to_match_out(m: Match) -> MatchOut:
    o = m.opportunity
    return MatchOut(
        title=o.title,
        org=o.org,
        type=o.type,
        source=o.source,
        source_url=o.source_url,
        location=o.location,
        remote=o.remote,
        deadline=o.deadline.isoformat() if o.deadline else None,
        cycle_window=o.cycle_window,
        last_verified=o.last_verified.isoformat() if o.last_verified else None,
        reason=m.reason,
        score=round(m.score, 3),
    )


@app.get("/paths/{profile_id}", response_model=PathResponse)
def get_path(profile_id: str) -> PathResponse:
    profile = _store.get(profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")

    roadmap = roadmaps_by_persona_track().get((profile.persona, profile.target_track))
    if roadmap is None:
        raise HTTPException(
            status_code=404,
            detail=f"No roadmap for persona={profile.persona} track={profile.target_track}",
        )

    gaps = gap_analysis(profile, roadmap, load_skill_categories())

    # "Not relevant" removal (docs/spec.md:292-293, R7) — the caller's pre-filter
    # match() expects (see app/matching.py's module docstring).
    dismissed = _interactions.not_relevant_source_urls(profile_id)
    programs = [o for o in load_programs() if o.source_url not in dismissed]
    tiers = match(profile, programs, today=date.today())

    return PathResponse(
        profile_id=profile_id,
        persona=profile.persona,
        target_track=profile.target_track,
        seniority=profile.seniority,
        summary=f"{profile.persona.replace('_', ' ')} -> {profile.target_track.replace('_', ' ')}",
        gap_analysis=[SkillGapOut(skill=g.skill, status=g.status) for g in gaps],
        roadmap_stages=[
            RoadmapStageOut(
                name=s.name,
                duration=s.duration,
                actions=[RoadmapActionOut(text=t, resource_url=u) for t, u in s.actions],
            )
            for s in roadmap.stages
        ],
        opportunities={tier: [_to_match_out(m) for m in ms] for tier, ms in tiers.items()},
    )


@app.post("/interactions", status_code=204)
def create_interaction(payload: InteractionCreateRequest) -> None:
    if _store.get(payload.profile_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")

    _interactions.create(
        profile_id=payload.profile_id,
        opportunity_source_url=payload.opportunity_source_url,
        kind=payload.kind,
        reason=payload.reason,
    )


@app.post("/profiles/{profile_id}/claim", response_model=ClaimProfileResponse)
def claim_profile(profile_id: str, user: AuthUser = Depends(require_user)) -> ClaimProfileResponse:
    """R9: attaches an anonymously-created profile to the signed-in user so it
    persists past the browser session. No-ops (claimed=False) if the profile
    doesn't exist or is already claimed — either way there's nothing more to do."""
    if _store.get(profile_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return ClaimProfileResponse(claimed=_store.claim(profile_id, user.id))


@app.get("/me/saved", response_model=list[CatalogEntryOut])
def get_saved(user: AuthUser = Depends(require_user)) -> list[CatalogEntryOut]:
    """R9: opportunities saved (kind='save' via POST /interactions) under any
    profile this user has claimed."""
    profile_ids = [pid for pid, _ in _store.list_by_user(user.id)]
    saved_urls = _interactions.saved_source_urls(profile_ids)
    programs_by_url = {o.source_url: o for o in load_programs()}
    return [
        _to_catalog_entry(programs_by_url[url]) for url in saved_urls if url in programs_by_url
    ]


def _to_catalog_entry(o: Opportunity) -> CatalogEntryOut:
    return CatalogEntryOut(
        source_url=o.source_url,
        title=o.title,
        org=o.org,
        deadline=o.deadline.isoformat() if o.deadline else None,
        cycle_window=o.cycle_window,
        last_verified=o.last_verified.isoformat() if o.last_verified else None,
    )


@app.get("/admin/opportunities", response_model=list[AdminOpportunityOut])
def get_admin_opportunities(user: AuthUser = Depends(require_admin)) -> list[AdminOpportunityOut]:
    """Read-only board view of the full catalog (all statuses, not just active) for
    /admin/review-all — filtering/grouping happens client-side. Same gating as
    /admin/review-queue; editing still goes through YAML + PR, never this page."""
    return [
        AdminOpportunityOut(
            source_url=o.source_url,
            title=o.title,
            org=o.org,
            type=o.type,
            tracks=list(o.tracks),
            seniority_min=o.seniority_min,
            seniority_max=o.seniority_max,
            location=o.location,
            remote=o.remote,
            paid=o.paid,
            visa_sponsorship=o.visa_sponsorship,
            deadline=o.deadline.isoformat() if o.deadline else None,
            cycle_window=o.cycle_window,
            recurring=o.recurring,
            is_bridge=o.is_bridge,
            status=o.status,
            last_verified=o.last_verified.isoformat() if o.last_verified else None,
        )
        for o in load_programs()
    ]


@app.get("/admin/review-queue", response_model=ReviewQueueResponse)
def get_review_queue(user: AuthUser = Depends(require_admin)) -> ReviewQueueResponse:
    """Reframed for v0's curated-only catalog — see ReviewQueueResponse's docstring.
    R9a: gated behind an admin allowlist (app/auth.py's ADMIN_EMAILS) on top of R9's
    sign-in. Still read-only — editing catalog content goes through YAML + PR."""
    today = date.today()
    programs = [o for o in load_programs() if o.status == "active"]

    expiring_soon = [
        o
        for o in programs
        if o.deadline is not None
        and today <= o.deadline <= today + timedelta(days=REVIEW_QUEUE_EXPIRING_SOON_DAYS)
    ]
    missing_data = [o for o in programs if o.deadline is None and o.cycle_window is None]

    counts = _interactions.not_relevant_counts()
    by_url = {o.source_url: o for o in programs}
    flagged = [
        FlaggedOpportunityOut(**_to_catalog_entry(by_url[url]).model_dump(), not_relevant_count=count)
        for url, count in counts.most_common()
        if url in by_url
    ]

    return ReviewQueueResponse(
        expiring_soon=[_to_catalog_entry(o) for o in expiring_soon],
        missing_data=[_to_catalog_entry(o) for o in missing_data],
        flagged=flagged,
    )

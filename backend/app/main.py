"""FastAPI app. v0 wires up only what R1-R8 need: POST /profiles and
GET /paths/{profile_id} (docs/spec.md:385-396). No auth (R9 is P1) — anonymous
profiles only.
"""

from __future__ import annotations

from datetime import date

from fastapi import FastAPI, HTTPException

from app.catalog import (
    load_programs,
    load_skill_categories,
    load_skills,
    roadmaps_by_persona_track,
)
from app.gap_analysis import gap_analysis
from app.intake import derive_seniority
from app.matching import Match, Profile, match
from app.schemas import (
    MatchOut,
    PathResponse,
    ProfileCreateRequest,
    ProfileCreateResponse,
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


@app.get("/skills", response_model=list[SkillOut])
def get_skills() -> list[SkillOut]:
    return [SkillOut(id=s.id, label=s.label, category=s.category) for s in load_skills()]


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
    tiers = match(profile, load_programs(), today=date.today())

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

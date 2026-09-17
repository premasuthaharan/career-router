from datetime import date

import pytest

from app.catalog import V0_PERSONAS, V0_TRACKS, Opportunity, load_programs
from app.intake import derive_seniority
from app.matching import (
    Profile,
    bridge_boost,
    deadline_urgency,
    freshness,
    match,
    reason_for,
    skill_coverage,
    tier_for,
)

TODAY = date(2026, 9, 17)


def make_opportunity(**overrides) -> Opportunity:
    defaults = dict(
        id="https://example.org/prog",
        source="curated",
        source_url="https://example.org/prog",
        title="Example Program",
        org="Example Org",
        type="fellowship",
        tracks=("technical_research",),
        seniority_min=0,
        seniority_max=2,
        required_skills=("ml_research", "pytorch"),
        nice_skills=("interpretability",),
        location="Remote (global)",
        remote=True,
        visa_sponsorship=None,
        paid=False,
        deadline=None,
        recurring=True,
        cycle_window="Rolling",
        is_bridge=True,
        description="An example.",
        status="active",
        last_verified=TODAY,
    )
    defaults.update(overrides)
    return Opportunity(**defaults)


# --- real catalog sanity checks -------------------------------------------------


def test_real_catalog_loads_and_validates_against_skill_vocab():
    programs = load_programs()
    assert len(programs) == 14
    assert {p.title for p in programs} == {
        "SPAR (Supervised Program for Alignment Research)",
        "MATS (ML Alignment & Theory Scholars)",
        "Technical AI Safety Course",
        "Frontier AI Governance Course",
        "AGI Strategy Course",
        "Global Challenges Project (GCP) Workshop",
        "Anthropic Fellows Program",
        "OpenAI Safety Fellowship",
        "ARENA (Alignment Research Engineer Accelerator)",
        "LASR Labs",
        "Astra Fellowship",
        "GovAI Seasonal Fellowship",
        "IAPS AI Policy Fellowship",
        "Apart Sprints",
    }


def test_all_12_v0_paths_meet_the_apply_now_exit_criteria():
    """docs/spec.md:406 — v0's own exit criteria: "All 12 paths render with >= 5
    apply-now matches." Checked with no country/commitment set, since that's the
    floor (a profile with a country or "full_switch" commitment only sees more)."""
    programs = load_programs()
    for persona in V0_PERSONAS:
        for track in V0_TRACKS:
            profile = Profile(
                persona=persona,
                seniority=derive_seniority(persona, years_experience=2),
                skills=frozenset(),
                target_track=track,
            )
            tiers = match(profile, programs, today=TODAY)
            assert len(tiers["apply_now"]) >= 5, f"{persona} x {track} fell short"


def test_undergrad_technical_profile_sees_v0_bridge_programs():
    profile = Profile(
        persona="undergraduate",
        seniority=0,
        skills=frozenset(),
        target_track="technical_research",
        commitment="full_switch",  # willing to travel — GCP is in-person only
    )
    tiers = match(profile, load_programs(), today=TODAY)
    apply_now_titles = {m.opportunity.title for m in tiers["apply_now"]}
    all_titles = {m.opportunity.title for tier in tiers.values() for m in tier}

    assert "SPAR (Supervised Program for Alignment Research)" in apply_now_titles
    assert "Technical AI Safety Course" in apply_now_titles
    assert "Global Challenges Project (GCP) Workshop" in apply_now_titles
    # MATS seniority_min=1 = s+1 for a seniority-0 user -> stretch, not apply_now
    assert "MATS (ML Alignment & Theory Scholars)" not in apply_now_titles
    assert "MATS (ML Alignment & Theory Scholars)" in all_titles
    # Governance-only BlueDot courses shouldn't show for a technical_research target
    assert "Frontier AI Governance Course" not in all_titles


def test_governance_profile_excludes_technical_only_program():
    profile = Profile(
        persona="policy_professional",
        seniority=0,
        skills=frozenset(),
        target_track="governance",
    )
    tiers = match(profile, load_programs(), today=TODAY)
    all_titles = {m.opportunity.title for tier in tiers.values() for m in tier}
    # tracks: [technical_research, lab_safety] only, no governance overlap
    assert "Technical AI Safety Course" not in all_titles


# --- unit tests on synthetic data -----------------------------------------------


def test_skill_coverage_no_prerequisites_is_full():
    opp = make_opportunity(required_skills=(), nice_skills=())
    profile = Profile(persona="undergraduate", seniority=0, skills=frozenset(), target_track="technical_research")
    assert skill_coverage(profile, opp) == 1.0


def test_skill_coverage_weights_nice_to_haves_half():
    opp = make_opportunity(required_skills=("ml_research",), nice_skills=("interpretability",))
    profile = Profile(
        persona="undergraduate",
        seniority=0,
        skills=frozenset({"ml_research"}),
        target_track="technical_research",
    )
    # have required (weight 1) out of total weight 1.5 -> 2/3
    assert skill_coverage(profile, opp) == pytest.approx(2 / 3)


def test_tier_for_apply_now_stretch_later():
    profile = Profile(persona="undergraduate", seniority=1, skills=frozenset(), target_track="technical_research")
    assert tier_for(profile, make_opportunity(seniority_min=0, seniority_max=1)) == "apply_now"
    assert tier_for(profile, make_opportunity(seniority_min=2, seniority_max=2)) == "stretch"
    assert tier_for(profile, make_opportunity(seniority_min=3, seniority_max=4)) == "later"


def test_tier_for_overqualified_returns_none():
    profile = Profile(persona="postdoc", seniority=4, skills=frozenset(), target_track="technical_research")
    assert tier_for(profile, make_opportunity(seniority_min=0, seniority_max=1)) is None


def test_deadline_urgency_zero_when_no_exact_date():
    opp = make_opportunity(deadline=None)
    assert deadline_urgency(opp, today=TODAY) == 0.0


def test_deadline_urgency_rises_near_deadline():
    near = make_opportunity(deadline=date(2026, 9, 20))
    far = make_opportunity(deadline=date(2026, 11, 1))
    assert deadline_urgency(near, today=TODAY) > deadline_urgency(far, today=TODAY)


def test_freshness_decays_with_age():
    fresh = make_opportunity(last_verified=TODAY)
    stale = make_opportunity(last_verified=date(2026, 8, 1))
    assert freshness(fresh, today=TODAY) == 1.0
    assert freshness(stale, today=TODAY) < 1.0


def test_bridge_boost():
    assert bridge_boost(make_opportunity(is_bridge=True)) == 1.0
    assert bridge_boost(make_opportunity(is_bridge=False)) == 0.0


def test_reason_for_names_strength_and_gap():
    opp = make_opportunity(required_skills=("ml_research", "pytorch"), nice_skills=())
    profile = Profile(
        persona="undergraduate",
        seniority=0,
        skills=frozenset({"ml_research"}),
        target_track="technical_research",
    )
    reason = reason_for(profile, opp)
    assert "ml_research" in reason
    assert "pytorch" in reason


def test_reason_for_no_prerequisites():
    opp = make_opportunity(required_skills=(), nice_skills=())
    profile = Profile(persona="undergraduate", seniority=0, skills=frozenset(), target_track="technical_research")
    assert reason_for(profile, opp) == "Open to all experience levels — no specific prerequisites."

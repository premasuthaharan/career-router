"""Matching: filter -> tier -> rank (docs/spec.md § Matching, R3).

v0 has no embeddings (R11 semantic ranking is P1, deferred — see PR history) and match
reasons (R12) are rule-based by design, not an LLM call — an LLM-written version is
deferred to R12a until usage shows the rule-based phrasing is a limiting factor.
semantic_sim's 0.30 weight folds into skill_coverage per the spec's own note
(docs/spec.md:288-289), so v0's score weights are:

    score = 0.70 * skill_coverage + 0.15 * bridge_boost
          + 0.10 * deadline_urgency + 0.05 * freshness

"Not relevant" removal (docs/spec.md:292-293) depends on the `interactions` table and
isn't implemented here — it's a pre-filter the caller applies before `match()` once
interactions are wired up.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.catalog import Opportunity

WEIGHT_SKILL_COVERAGE = 0.70
WEIGHT_BRIDGE_BOOST = 0.15
WEIGHT_DEADLINE_URGENCY = 0.10
WEIGHT_FRESHNESS = 0.05

DEADLINE_URGENCY_WINDOW_DAYS = 60  # docs/spec.md:291 — 0 beyond 60 days
FRESHNESS_FULL_CREDIT_DAYS = 7  # matches the R5 freshness target (docs/spec.md:64)
FRESHNESS_ZERO_CREDIT_DAYS = 30

LATER_TIER_CAP = 5  # docs/spec.md:281


@dataclass(frozen=True)
class Profile:
    """Mirrors the fields of the `profiles` table matching uses (docs/spec.md:195-207)."""

    persona: str
    seniority: int  # 0-4
    skills: frozenset[str]
    target_track: str
    country: str | None = None
    needs_visa: bool = False
    remote_only: bool = False
    paid_only: bool = False
    commitment: str | None = None  # full_switch | exploring


@dataclass(frozen=True)
class Match:
    opportunity: Opportunity
    tier: str  # apply_now | stretch | later
    score: float
    skill_coverage: float
    reason: str


def passes_hard_filters(profile: Profile, opp: Opportunity, *, today: date) -> bool:
    """docs/spec.md:267-273.

    Note: the spec's intake describes a "remote/relocate" constraint, but the data
    model (docs/spec.md:195-207) only has `remote_only` and `country` — there's no
    "willing to relocate" flag. We treat `commitment == "full_switch"` as an implicit
    relocation signal until the schema grows a dedicated field. `opp.location` is a
    free-text string (e.g. "Berkeley, CA, USA / London, UK"), so the country match
    below is a substring check, not exact — flagged as a known limitation.
    """
    if opp.status != "active":
        return False
    if opp.deadline is not None and opp.deadline < today:
        return False
    if not set(opp.tracks) & {profile.target_track}:
        return False
    if profile.remote_only and not opp.remote:
        return False
    if not profile.remote_only and not opp.remote:
        location_matches_country = bool(
            profile.country and opp.location and profile.country.lower() in opp.location.lower()
        )
        willing_to_relocate = profile.commitment == "full_switch"
        if not (location_matches_country or willing_to_relocate):
            return False
    if profile.needs_visa and not (opp.visa_sponsorship or opp.remote):
        return False
    if profile.paid_only and not opp.paid:
        return False
    return True


def skill_coverage(profile: Profile, opp: Opportunity) -> float:
    """docs/spec.md:287: share of required_skills the user has, nice-to-haves count
    half. Interpretation: nice-to-haves also add half-weight to the denominator (an
    opportunity with only nice-to-haves and none of them met isn't "0% covered" in the
    same way as missing every required skill). Opportunities with no required or nice
    skills listed (e.g. SPAR, GCP — no prerequisites) get full coverage."""
    required = set(opp.required_skills)
    nice = set(opp.nice_skills)
    total_weight = len(required) + 0.5 * len(nice)
    if total_weight == 0:
        return 1.0
    have = len(required & profile.skills) + 0.5 * len(nice & profile.skills)
    return have / total_weight


def bridge_boost(opp: Opportunity) -> float:
    """docs/spec.md:290. v0's catalog doesn't flag bridge status per-persona, only
    per-listing — use `is_bridge` directly."""
    return 1.0 if opp.is_bridge else 0.0


def deadline_urgency(opp: Opportunity, *, today: date) -> float:
    """docs/spec.md:291. Recurring programs with only a cycle_window (no exact
    deadline) score 0 here — their reminders fire off the window start instead
    (docs/spec.md:351), not ranking urgency."""
    if opp.deadline is None:
        return 0.0
    days_out = (opp.deadline - today).days
    if days_out < 0 or days_out > DEADLINE_URGENCY_WINDOW_DAYS:
        return 0.0
    return 1.0 - (days_out / DEADLINE_URGENCY_WINDOW_DAYS)


def freshness(opp: Opportunity, *, today: date) -> float:
    """The spec weights freshness (docs/spec.md:285) but doesn't give a formula. Full
    credit inside the R5 7-day target, linear decay to 0 by 30 days."""
    if opp.last_verified is None:
        return 0.0
    days_old = (today - opp.last_verified).days
    if days_old <= FRESHNESS_FULL_CREDIT_DAYS:
        return 1.0
    if days_old >= FRESHNESS_ZERO_CREDIT_DAYS:
        return 0.0
    span = FRESHNESS_ZERO_CREDIT_DAYS - FRESHNESS_FULL_CREDIT_DAYS
    return 1.0 - (days_old - FRESHNESS_FULL_CREDIT_DAYS) / span


def score(profile: Profile, opp: Opportunity, *, today: date) -> float:
    return (
        WEIGHT_SKILL_COVERAGE * skill_coverage(profile, opp)
        + WEIGHT_BRIDGE_BOOST * bridge_boost(opp)
        + WEIGHT_DEADLINE_URGENCY * deadline_urgency(opp, today=today)
        + WEIGHT_FRESHNESS * freshness(opp, today=today)
    )


def tier_for(profile: Profile, opp: Opportunity) -> str | None:
    """docs/spec.md:275-281. Returns None if the opportunity fits no tier (e.g. the
    user is already senior to it — overqualified, not "later")."""
    s = profile.seniority
    lo, hi = opp.seniority_min, opp.seniority_max
    if lo is None or hi is None:
        return "apply_now"  # no seniority range set on the listing — open to all
    if lo <= s <= hi:
        return "apply_now"
    if lo == s + 1 or 0.5 <= skill_coverage(profile, opp) <= 0.8:
        return "stretch"
    if lo >= s + 2:
        return "later"
    return None


def reason_for(profile: Profile, opp: Opportunity) -> str:
    """R12's rule-based one-line match reason — no LLM call, generated for every match
    rather than a top-20-only batched call. Names at most one matched strength and one
    gap (docs/spec.md § Matching, "4. Explanations"). An LLM-written version on top of
    this is deferred as R12a."""
    have_required = sorted(set(opp.required_skills) & profile.skills)
    have_nice = sorted(set(opp.nice_skills) & profile.skills)
    missing_required = sorted(set(opp.required_skills) - profile.skills)

    strength = (have_required or have_nice or [None])[0]
    gap = (missing_required or [None])[0]

    if strength and gap:
        return f"Matches your {strength} experience; missing {gap}."
    if strength:
        return f"Matches your {strength} experience."
    if gap:
        return f"Open to newcomers; would build your {gap}."
    return "Open to all experience levels — no specific prerequisites."


def match(
    profile: Profile,
    opportunities: list[Opportunity],
    *,
    today: date | None = None,
) -> dict[str, list[Match]]:
    """Runs filter -> tier -> rank for one profile against the active catalog."""
    today = today or date.today()
    tiers: dict[str, list[Match]] = {"apply_now": [], "stretch": [], "later": []}

    for opp in opportunities:
        if not passes_hard_filters(profile, opp, today=today):
            continue
        tier = tier_for(profile, opp)
        if tier is None:
            continue
        tiers[tier].append(
            Match(
                opportunity=opp,
                tier=tier,
                score=score(profile, opp, today=today),
                skill_coverage=skill_coverage(profile, opp),
                reason=reason_for(profile, opp),
            )
        )

    for matches in tiers.values():
        matches.sort(key=lambda m: m.score, reverse=True)
    tiers["later"] = tiers["later"][:LATER_TIER_CAP]
    return tiers

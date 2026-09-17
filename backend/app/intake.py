"""Derives the intake-form `seniority` field (docs/spec.md:200: "derived,
user-editable"). The spec defines the 0-4 scale (docs/spec.md:189-190) but not the
exact derivation from persona + years_experience — this is a first-pass rule. The API
always accepts a `seniority_override` so a user can correct it, per "user-editable".
"""

from __future__ import annotations


def derive_seniority(persona: str, years_experience: int | None) -> int:
    years = years_experience or 0

    if persona == "undergraduate":
        return 0
    if persona == "grad_student":
        # "1 = early (0-2yrs or MS), 2 = mid (PhD or 3-5yrs)" (docs/spec.md:189-190) —
        # treat years_experience as a proxy for how far into the PhD they are.
        return 2 if years >= 3 else 1
    # swe_ml_engineer, policy_professional, and any future persona
    if years >= 5:
        return 3
    if years >= 3:
        return 2
    return 1

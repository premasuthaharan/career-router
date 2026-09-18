"""R13: weekly digest + deadline reminders (docs/spec.md:173, :387, :391). Pure logic
only — no DB, no network, no wall-clock reads — so it's pytest-covered like
matching.py/fit_quiz.py. The IO glue (fetching users/profiles, sending via Resend,
recording interaction state) lives in app/notifications_job.py, which is not
unit-tested, mirroring this repo's untested Postgres-backed stores.

Notification state reuses the `interactions` table via new `kind` values instead of a
new table: "digested" (already shown in a digest for this profile), "reminded_14" /
"reminded_3" (a deadline reminder already fired for this profile+opportunity+window).
This makes the job idempotent against re-runs on the same day.

Known v1 limitation: reminders only fire for opportunities with an exact `deadline`.
Recurring programs with only a `cycle_window` (docs/spec.md:360's "fires at the start
of a window") aren't covered — `cycle_window` is unstructured free text with no
parseable start date in the catalog schema today.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.catalog import Opportunity
from app.matching import Match

REMINDER_WINDOWS_DAYS = (14, 3)


@dataclass(frozen=True)
class DigestItem:
    profile_id: str
    profile_label: str  # e.g. "technical research (undergraduate)"
    match: Match


@dataclass(frozen=True)
class ReminderItem:
    opportunity: Opportunity
    days_out: int  # 14 or 3


def select_digest_items(
    *,
    profile_id: str,
    profile_label: str,
    tiers: dict[str, list[Match]],
    already_digested: set[str],
) -> list[DigestItem]:
    """New apply-now/stretch matches this profile hasn't been digested on before."""
    candidates = tiers.get("apply_now", []) + tiers.get("stretch", [])
    return [
        DigestItem(profile_id=profile_id, profile_label=profile_label, match=m)
        for m in candidates
        if m.opportunity.source_url not in already_digested
    ]


def due_reminders(
    saved: list[Opportunity], *, today: date, already_reminded: dict[int, set[str]]
) -> list[ReminderItem]:
    """Saved opportunities whose exact deadline is exactly 14 or exactly 3 days out
    today, excluding ones already reminded for that window (already_reminded maps
    window days -> already-reminded source_urls)."""
    due = []
    for opp in saved:
        if opp.deadline is None:
            continue
        days_out = (opp.deadline - today).days
        if days_out in REMINDER_WINDOWS_DAYS and opp.source_url not in already_reminded.get(
            days_out, set()
        ):
            due.append(ReminderItem(opportunity=opp, days_out=days_out))
    return due


def render_digest_email(items: list[DigestItem]) -> tuple[str, str]:
    """Returns (subject, plain-text body). Groups by profile_label only when more than
    one distinct label is present."""
    labels = {i.profile_label for i in items}
    lines = ["New matches from [PRODUCT NAME] this week:", ""]
    for item in items:
        o = item.match.opportunity
        prefix = f"[{item.profile_label}] " if len(labels) > 1 else ""
        lines.append(f"- {prefix}{o.title} ({o.org}) — {item.match.reason}")
        lines.append(f"  {o.source_url}")
    subject = f"[PRODUCT NAME]: {len(items)} new match{'es' if len(items) != 1 else ''} this week"
    return subject, "\n".join(lines)


def render_reminder_email(item: ReminderItem) -> tuple[str, str]:
    o = item.opportunity
    subject = f"[PRODUCT NAME]: {o.title} closes in {item.days_out} days"
    body = (
        f"You saved {o.title} ({o.org}).\n\n"
        f"Deadline: {o.deadline.isoformat() if o.deadline else 'unknown'} "
        f"({item.days_out} days from now)\n"
        f"{o.source_url}\n"
    )
    return subject, body

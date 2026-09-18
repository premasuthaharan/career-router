"""R13 cron entrypoint — run daily via .github/workflows/notifications.yml. IO glue
around app/notifications.py's pure logic: resolves users -> emails via Supabase's
admin REST API (same auth pattern as app/auth.py, not a direct `auth` schema query,
since nothing else in this codebase assumes DATABASE_URL's role can cross into it),
fetches profiles/matches/saved opportunities via the existing stores, sends via Resend,
and records interaction state so re-runs don't double-send.

No-ops (prints and exits) if DATABASE_URL isn't set — mirrors profile_store_from_env's
in-memory fallback, which has nothing durable to notify about.
"""

from __future__ import annotations

import os
from datetime import date

import httpx
import psycopg
import resend
from dotenv import load_dotenv

from app.catalog import load_programs
from app.interactions import interaction_store_from_env
from app.matching import match
from app.notifications import (
    due_reminders,
    render_digest_email,
    render_reminder_email,
    select_digest_items,
)
from app.store import profile_store_from_env

DIGEST_WEEKDAY = 0  # Monday; the spec doesn't pin a day


def _claimed_user_emails(supabase_url: str, service_role_key: str) -> dict[str, str]:
    """Paginate GET /auth/v1/admin/users -> {user_id: email}."""
    emails: dict[str, str] = {}
    page = 1
    while True:
        resp = httpx.get(
            f"{supabase_url}/auth/v1/admin/users",
            params={"page": page, "per_page": 1000},
            headers={"apikey": service_role_key, "Authorization": f"Bearer {service_role_key}"},
            timeout=10.0,
        )
        resp.raise_for_status()
        users = resp.json().get("users", [])
        if not users:
            break
        for u in users:
            if u.get("id") and u.get("email"):
                emails[u["id"]] = u["email"]
        page += 1
    return emails


def _send(to: str, subject: str, text: str, *, from_email: str) -> None:
    resend.Emails.send({"from": from_email, "to": to, "subject": subject, "text": text})


def run(*, today: date | None = None) -> None:
    load_dotenv()
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("notifications_job: no DATABASE_URL, nothing to do")
        return

    supabase_url = os.environ["SUPABASE_URL"]
    service_role_key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    from_email = os.environ["RESEND_FROM_EMAIL"]
    resend.api_key = os.environ["RESEND_API_KEY"]

    today = today or date.today()
    store = profile_store_from_env()
    interactions = interaction_store_from_env()
    programs = [o for o in load_programs() if o.status == "active"]
    programs_by_url = {o.source_url: o for o in programs}

    # Distinct claimed user_ids: no ProfileStore method returns this directly (it's a
    # one-off cross-cutting query), so it's queried straight here rather than adding a
    # single-purpose store method.
    with psycopg.connect(database_url) as conn:
        rows = conn.execute(
            "select distinct user_id from profiles where user_id is not null"
        ).fetchall()
    user_ids = {str(r[0]) for r in rows}

    user_emails = _claimed_user_emails(supabase_url, service_role_key)

    for user_id in user_ids:
        email = user_emails.get(user_id)
        if not email:
            continue

        profiles = store.list_by_user(user_id)

        if today.weekday() == DIGEST_WEEKDAY:
            digest_items = []
            for profile_id, profile in profiles:
                tiers = match(profile, programs, today=today)
                already = interactions.digested_source_urls(profile_id)
                label = f"{profile.target_track.replace('_', ' ')} ({profile.persona.replace('_', ' ')})"
                digest_items += select_digest_items(
                    profile_id=profile_id,
                    profile_label=label,
                    tiers=tiers,
                    already_digested=already,
                )
            if digest_items:
                subject, body = render_digest_email(digest_items)
                _send(email, subject, body, from_email=from_email)
                for item in digest_items:
                    interactions.create(
                        profile_id=item.profile_id,
                        opportunity_source_url=item.match.opportunity.source_url,
                        kind="digested",
                        reason=None,
                    )

        for profile_id, _ in profiles:
            saved_urls = interactions.saved_source_urls([profile_id])
            saved = [programs_by_url[u] for u in saved_urls if u in programs_by_url]
            already_reminded = {
                days: interactions.reminded_source_urls(profile_id, days_out=days)
                for days in (14, 3)
            }
            for reminder in due_reminders(saved, today=today, already_reminded=already_reminded):
                subject, body = render_reminder_email(reminder)
                _send(email, subject, body, from_email=from_email)
                interactions.create(
                    profile_id=profile_id,
                    opportunity_source_url=reminder.opportunity.source_url,
                    kind=f"reminded_{reminder.days_out}",
                    reason=None,
                )


if __name__ == "__main__":
    run()

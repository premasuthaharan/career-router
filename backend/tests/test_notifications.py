from datetime import date

from app.catalog import Opportunity
from app.matching import Match
from app.notifications import (
    due_reminders,
    render_digest_email,
    render_reminder_email,
    select_digest_items,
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
        required_skills=("ml_research",),
        nice_skills=(),
        location="Remote (global)",
        remote=True,
        visa_sponsorship=None,
        paid=False,
        deadline=None,
        recurring=True,
        cycle_window="Rolling",
        is_bridge=False,
        description="An example.",
        status="active",
        last_verified=TODAY,
    )
    defaults.update(overrides)
    return Opportunity(**defaults)


def make_match(opportunity: Opportunity, *, tier: str = "apply_now") -> Match:
    return Match(
        opportunity=opportunity,
        tier=tier,
        score=0.9,
        skill_coverage=1.0,
        reason="Matches your ml_research experience.",
    )


# --- select_digest_items ---------------------------------------------------------


def test_select_digest_items_pulls_from_apply_now_and_stretch_only():
    apply_now_opp = make_opportunity(source_url="https://a.example/")
    stretch_opp = make_opportunity(source_url="https://b.example/")
    later_opp = make_opportunity(source_url="https://c.example/")
    tiers = {
        "apply_now": [make_match(apply_now_opp, tier="apply_now")],
        "stretch": [make_match(stretch_opp, tier="stretch")],
        "later": [make_match(later_opp, tier="later")],
    }

    items = select_digest_items(
        profile_id="p1", profile_label="technical research", tiers=tiers, already_digested=set()
    )

    urls = {i.match.opportunity.source_url for i in items}
    assert urls == {"https://a.example/", "https://b.example/"}


def test_select_digest_items_excludes_already_digested():
    opp = make_opportunity(source_url="https://a.example/")
    tiers = {"apply_now": [make_match(opp)], "stretch": [], "later": []}

    items = select_digest_items(
        profile_id="p1",
        profile_label="technical research",
        tiers=tiers,
        already_digested={"https://a.example/"},
    )

    assert items == []


# --- due_reminders -----------------------------------------------------------------


def test_due_reminders_fires_at_exactly_14_and_3_days():
    saved = [
        make_opportunity(source_url="https://a.example/", deadline=date(2026, 10, 1)),  # 14 days
        make_opportunity(source_url="https://b.example/", deadline=date(2026, 9, 20)),  # 3 days
        make_opportunity(source_url="https://c.example/", deadline=date(2026, 9, 25)),  # 8 days
    ]

    due = due_reminders(saved, today=TODAY, already_reminded={})

    fired = {(r.opportunity.source_url, r.days_out) for r in due}
    assert fired == {("https://a.example/", 14), ("https://b.example/", 3)}


def test_due_reminders_skips_opportunities_with_no_exact_deadline():
    saved = [make_opportunity(source_url="https://a.example/", deadline=None, cycle_window="Rolling")]

    due = due_reminders(saved, today=TODAY, already_reminded={})

    assert due == []


def test_due_reminders_skips_already_reminded():
    saved = [make_opportunity(source_url="https://a.example/", deadline=date(2026, 10, 1))]  # 14 days

    due = due_reminders(saved, today=TODAY, already_reminded={14: {"https://a.example/"}})

    assert due == []


# --- rendering ---------------------------------------------------------------------


def test_render_digest_email_mentions_title_and_url():
    opp = make_opportunity(title="SPAR", org="SPAR Org", source_url="https://spar.example/")
    items = select_digest_items(
        profile_id="p1",
        profile_label="technical research",
        tiers={"apply_now": [make_match(opp)], "stretch": [], "later": []},
        already_digested=set(),
    )

    subject, body = render_digest_email(items)

    assert "SPAR" in body
    assert "https://spar.example/" in body
    assert "1" in subject


def test_render_digest_email_labels_when_multiple_profiles():
    opp_a = make_opportunity(source_url="https://a.example/", title="A")
    opp_b = make_opportunity(source_url="https://b.example/", title="B")
    items = [
        *select_digest_items(
            profile_id="p1",
            profile_label="technical research",
            tiers={"apply_now": [make_match(opp_a)], "stretch": [], "later": []},
            already_digested=set(),
        ),
        *select_digest_items(
            profile_id="p2",
            profile_label="governance",
            tiers={"apply_now": [make_match(opp_b)], "stretch": [], "later": []},
            already_digested=set(),
        ),
    ]

    _, body = render_digest_email(items)

    assert "[technical research]" in body
    assert "[governance]" in body


def test_render_reminder_email_mentions_deadline_and_url():
    opp = make_opportunity(
        title="MATS", org="MATS Org", source_url="https://mats.example/", deadline=date(2026, 10, 1)
    )
    from app.notifications import ReminderItem

    subject, body = render_reminder_email(ReminderItem(opportunity=opp, days_out=14))

    assert "MATS" in subject
    assert "14 days" in subject
    assert "https://mats.example/" in body
    assert "2026-10-01" in body

from app.matching import Profile
from app.store import InMemoryProfileStore


def make_profile(**overrides) -> Profile:
    defaults = dict(
        persona="undergraduate",
        seniority=0,
        skills=frozenset(),
        target_track="technical_research",
    )
    defaults.update(overrides)
    return Profile(**defaults)


def test_claim_attaches_profile_to_user():
    store = InMemoryProfileStore()
    profile_id = store.create(make_profile())

    assert store.claim(profile_id, "user-1") is True
    assert store.list_by_user("user-1") == [(profile_id, make_profile())]


def test_claim_is_a_noop_once_already_claimed():
    store = InMemoryProfileStore()
    profile_id = store.create(make_profile())

    assert store.claim(profile_id, "user-1") is True
    # Same user calling again, or a different user trying to grab it — both no-op.
    assert store.claim(profile_id, "user-1") is False
    assert store.claim(profile_id, "user-2") is False
    assert store.list_by_user("user-2") == []


def test_claim_unknown_profile_returns_false():
    store = InMemoryProfileStore()
    assert store.claim("does-not-exist", "user-1") is False


def test_list_by_user_empty_when_nothing_claimed():
    store = InMemoryProfileStore()
    store.create(make_profile())
    assert store.list_by_user("user-1") == []

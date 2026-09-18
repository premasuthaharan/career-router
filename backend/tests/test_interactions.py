from app.interactions import InMemoryInteractionStore


def test_saved_source_urls_filters_by_kind_and_profile_ids():
    store = InMemoryInteractionStore()
    store.create(profile_id="p1", opportunity_source_url="https://a.example/", kind="save", reason=None)
    store.create(profile_id="p1", opportunity_source_url="https://b.example/", kind="not_relevant", reason=None)
    store.create(profile_id="p2", opportunity_source_url="https://c.example/", kind="save", reason=None)
    store.create(profile_id="p3", opportunity_source_url="https://d.example/", kind="save", reason=None)

    assert store.saved_source_urls(["p1", "p2"]) == {"https://a.example/", "https://c.example/"}
    assert store.saved_source_urls(["p3"]) == {"https://d.example/"}
    assert store.saved_source_urls([]) == set()
    assert store.saved_source_urls(["does-not-exist"]) == set()


def test_digested_source_urls_filters_by_kind_and_profile():
    store = InMemoryInteractionStore()
    store.create(profile_id="p1", opportunity_source_url="https://a.example/", kind="digested", reason=None)
    store.create(profile_id="p1", opportunity_source_url="https://b.example/", kind="save", reason=None)
    store.create(profile_id="p2", opportunity_source_url="https://c.example/", kind="digested", reason=None)

    assert store.digested_source_urls("p1") == {"https://a.example/"}
    assert store.digested_source_urls("p2") == {"https://c.example/"}
    assert store.digested_source_urls("does-not-exist") == set()


def test_reminded_source_urls_filters_by_days_out_and_profile():
    store = InMemoryInteractionStore()
    store.create(profile_id="p1", opportunity_source_url="https://a.example/", kind="reminded_14", reason=None)
    store.create(profile_id="p1", opportunity_source_url="https://b.example/", kind="reminded_3", reason=None)
    store.create(profile_id="p2", opportunity_source_url="https://c.example/", kind="reminded_14", reason=None)

    assert store.reminded_source_urls("p1", days_out=14) == {"https://a.example/"}
    assert store.reminded_source_urls("p1", days_out=3) == {"https://b.example/"}
    assert store.reminded_source_urls("p2", days_out=14) == {"https://c.example/"}
    assert store.reminded_source_urls("p1", days_out=999) == set()

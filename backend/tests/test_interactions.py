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

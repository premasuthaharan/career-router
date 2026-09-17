from fastapi.testclient import TestClient

import app.main as main
from app.store import InMemoryProfileStore

# Tests always run against an in-memory store, never real Supabase, regardless of
# whether DATABASE_URL is set in the environment.
main._store = InMemoryProfileStore()
client = TestClient(main.app)


def test_create_profile_and_get_path():
    create_resp = client.post(
        "/profiles",
        json={
            "persona": "undergraduate",
            "years_experience": 0,
            "skills": ["ml_research"],
            "target_track": "technical_research",
            "commitment": "full_switch",
        },
    )
    assert create_resp.status_code == 200
    profile_id = create_resp.json()["profile_id"]

    path_resp = client.get(f"/paths/{profile_id}")
    assert path_resp.status_code == 200
    body = path_resp.json()

    assert body["persona"] == "undergraduate"
    assert body["target_track"] == "technical_research"
    assert body["seniority"] == 0
    assert {"apply_now", "stretch", "later"} == set(body["opportunities"].keys())
    assert len(body["roadmap_stages"]) == 4
    assert any(g["skill"] == "ml_research" and g["status"] == "have" for g in body["gap_analysis"])
    apply_now_titles = {o["title"] for o in body["opportunities"]["apply_now"]}
    assert "SPAR (Supervised Program for Alignment Research)" in apply_now_titles


def test_get_skills_returns_full_vocab():
    resp = client.get("/skills")
    assert resp.status_code == 200
    body = resp.json()
    ids = {s["id"] for s in body}
    assert "ml_research" in ids
    assert all({"id", "label", "category"} == set(s.keys()) for s in body)


def test_get_path_unknown_profile_404s():
    resp = client.get("/paths/does-not-exist")
    assert resp.status_code == 404


def test_seniority_override_respected():
    resp = client.post(
        "/profiles",
        json={
            "persona": "swe_ml_engineer",
            "years_experience": 1,
            "skills": [],
            "target_track": "technical_research",
            "seniority_override": 4,
        },
    )
    profile_id = resp.json()["profile_id"]
    path = client.get(f"/paths/{profile_id}")
    assert path.json()["seniority"] == 4

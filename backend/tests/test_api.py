from fastapi.testclient import TestClient

import app.main as main
from app.auth import AuthUser, require_admin, require_user
from app.catalog import load_programs
from app.interactions import InMemoryInteractionStore
from app.resume_parsing import ParsedProfile, get_resume_parser
from app.store import InMemoryProfileStore

# Tests always run against in-memory stores, never real Supabase, regardless of
# whether DATABASE_URL is set in the environment.
main._store = InMemoryProfileStore()
main._interactions = InMemoryInteractionStore()
client = TestClient(main.app)

TEST_USER = AuthUser(id="11111111-1111-1111-1111-111111111111", email="user@example.com")
TEST_ADMIN = AuthUser(id="22222222-2222-2222-2222-222222222222", email="admin@example.com")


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


def test_not_relevant_removes_opportunity_from_later_paths():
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
    profile_id = create_resp.json()["profile_id"]

    before = client.get(f"/paths/{profile_id}").json()
    spar_url = "https://sparai.org/"
    all_titles_before = {
        m["source_url"] for tier in before["opportunities"].values() for m in tier
    }
    assert spar_url in all_titles_before

    interaction_resp = client.post(
        "/interactions",
        json={
            "profile_id": profile_id,
            "opportunity_source_url": spar_url,
            "kind": "not_relevant",
        },
    )
    assert interaction_resp.status_code == 204

    after = client.get(f"/paths/{profile_id}").json()
    all_urls_after = {m["source_url"] for tier in after["opportunities"].values() for m in tier}
    assert spar_url not in all_urls_after


def test_interaction_requires_existing_profile():
    resp = client.post(
        "/interactions",
        json={
            "profile_id": "does-not-exist",
            "opportunity_source_url": "https://example.com",
            "kind": "not_relevant",
        },
    )
    assert resp.status_code == 404


def test_admin_review_queue_requires_sign_in():
    resp = client.get("/admin/review-queue")
    assert resp.status_code == 401


def test_admin_opportunities_requires_sign_in():
    resp = client.get("/admin/opportunities")
    assert resp.status_code == 401


def test_admin_opportunities_returns_full_catalog():
    main.app.dependency_overrides[require_admin] = lambda: TEST_ADMIN
    try:
        resp = client.get("/admin/opportunities")
    finally:
        main.app.dependency_overrides.pop(require_admin, None)

    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == len(load_programs())
    entry = body[0]
    assert {
        "source_url",
        "title",
        "org",
        "type",
        "tracks",
        "seniority_min",
        "seniority_max",
        "location",
        "remote",
        "paid",
        "visa_sponsorship",
        "deadline",
        "cycle_window",
        "recurring",
        "is_bridge",
        "status",
        "last_verified",
    } <= entry.keys()


def test_review_queue_reflects_real_flags_not_fabricated_confidence():
    main._interactions = InMemoryInteractionStore()  # isolate from other tests' flags

    create_resp = client.post(
        "/profiles",
        json={
            "persona": "undergraduate",
            "years_experience": 0,
            "skills": [],
            "target_track": "technical_research",
        },
    )
    profile_id = create_resp.json()["profile_id"]
    client.post(
        "/interactions",
        json={
            "profile_id": profile_id,
            "opportunity_source_url": "https://sparai.org/",
            "kind": "not_relevant",
        },
    )

    main.app.dependency_overrides[require_admin] = lambda: TEST_ADMIN
    try:
        resp = client.get("/admin/review-queue")
    finally:
        main.app.dependency_overrides.pop(require_admin, None)

    assert resp.status_code == 200
    body = resp.json()
    assert set(body.keys()) == {"expiring_soon", "missing_data", "flagged"}
    flagged_urls = {f["source_url"]: f["not_relevant_count"] for f in body["flagged"]}
    assert flagged_urls.get("https://sparai.org/") == 1


def test_claim_profile_requires_sign_in():
    create_resp = client.post(
        "/profiles",
        json={
            "persona": "undergraduate",
            "years_experience": 0,
            "skills": [],
            "target_track": "technical_research",
        },
    )
    profile_id = create_resp.json()["profile_id"]

    resp = client.post(f"/profiles/{profile_id}/claim")
    assert resp.status_code == 401


def test_claim_profile_and_list_saved_opportunities():
    create_resp = client.post(
        "/profiles",
        json={
            "persona": "undergraduate",
            "years_experience": 0,
            "skills": [],
            "target_track": "technical_research",
        },
    )
    profile_id = create_resp.json()["profile_id"]

    main.app.dependency_overrides[require_user] = lambda: TEST_USER
    try:
        claim_resp = client.post(f"/profiles/{profile_id}/claim")
        assert claim_resp.status_code == 200
        assert claim_resp.json() == {"claimed": True}

        # Claiming again (e.g. a duplicate call) is a harmless no-op.
        second_claim = client.post(f"/profiles/{profile_id}/claim")
        assert second_claim.json() == {"claimed": False}

        save_resp = client.post(
            "/interactions",
            json={
                "profile_id": profile_id,
                "opportunity_source_url": "https://sparai.org/",
                "kind": "save",
            },
        )
        assert save_resp.status_code == 204

        saved_resp = client.get("/me/saved")
        assert saved_resp.status_code == 200
        assert {s["source_url"] for s in saved_resp.json()} == {"https://sparai.org/"}
    finally:
        main.app.dependency_overrides.pop(require_user, None)


def test_claim_profile_404s_for_unknown_profile():
    main.app.dependency_overrides[require_user] = lambda: TEST_USER
    try:
        resp = client.post("/profiles/does-not-exist/claim")
        assert resp.status_code == 404
    finally:
        main.app.dependency_overrides.pop(require_user, None)


class _FakeResumeParser:
    def __init__(self, result: ParsedProfile) -> None:
        self._result = result

    def parse(self, resume_text: str) -> ParsedProfile:
        return self._result


def test_parse_resume_returns_draft_profile():
    fake = _FakeResumeParser(
        ParsedProfile(persona="undergraduate", years_experience=2, skills=("ml_research",))
    )
    main.app.dependency_overrides[get_resume_parser] = lambda: fake
    try:
        resp = client.post("/profiles/parse", json={"resume_text": "some resume text"})
    finally:
        main.app.dependency_overrides.pop(get_resume_parser, None)

    assert resp.status_code == 200
    assert resp.json() == {
        "persona": "undergraduate",
        "years_experience": 2,
        "skills": ["ml_research"],
    }


def test_parse_resume_end_to_end_with_real_keyword_matcher():
    # No dependency override — exercises the real KeywordResumeParser through
    # the endpoint, not just the fake above.
    resp = client.post(
        "/profiles/parse",
        json={"resume_text": "PhD candidate with 4 years of experience in PyTorch."},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["persona"] == "grad_student"
    assert body["years_experience"] == 4
    assert "pytorch" in body["skills"]


def test_get_fit_quiz_returns_eight_questions():
    resp = client.get("/fit-quiz")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 8
    for q in body:
        assert {"id", "text", "options"} == set(q.keys())
        assert {"technical_research", "lab_safety", "governance"} == {
            o["track"] for o in q["options"]
        }


def test_submit_fit_quiz_returns_clear_majority_track():
    questions = client.get("/fit-quiz").json()
    answers = {q["id"]: "governance" for q in questions[:5]}
    for q in questions[5:]:
        answers[q["id"]] = "lab_safety"

    resp = client.post("/fit-quiz", json={"answers": answers})
    assert resp.status_code == 200
    assert resp.json() == {"tracks": ["governance"]}


def test_submit_fit_quiz_incomplete_answers_422s():
    questions = client.get("/fit-quiz").json()
    answers = {questions[0]["id"]: "governance"}
    resp = client.post("/fit-quiz", json={"answers": answers})
    assert resp.status_code == 422


def test_submit_fit_quiz_unknown_track_422s():
    questions = client.get("/fit-quiz").json()
    answers = {q["id"]: "governance" for q in questions}
    answers[questions[0]["id"]] = "not_a_real_track"
    resp = client.post("/fit-quiz", json={"answers": answers})
    assert resp.status_code == 422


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

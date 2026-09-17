from app.catalog import load_skill_categories, roadmaps_by_persona_track
from app.gap_analysis import gap_analysis
from app.matching import Profile


def test_have_partial_missing_against_real_catalog():
    roadmap = roadmaps_by_persona_track()[("undergraduate", "technical_research")]
    # typical_skills: ml_research, pytorch, math_theory, research_writing
    profile = Profile(
        persona="undergraduate",
        seniority=0,
        skills=frozenset({"ml_research", "tensorflow"}),  # tensorflow is adjacent to pytorch
        target_track="technical_research",
    )
    gaps = {g.skill: g.status for g in gap_analysis(profile, roadmap, load_skill_categories())}

    assert gaps["ml_research"] == "have"
    assert gaps["pytorch"] == "partial"  # not held, but tensorflow is same category
    # math_theory and research_writing are also in the "ml_and_research" category, so
    # holding ml_research counts as partial toward them too under this heuristic — a
    # known coarseness of category-based "partial" (see gap_analysis.py docstring).
    assert gaps["math_theory"] == "partial"
    assert gaps["research_writing"] == "partial"


def test_no_skills_are_all_missing():
    roadmap = roadmaps_by_persona_track()[("policy_professional", "governance")]
    profile = Profile(
        persona="policy_professional",
        seniority=0,
        skills=frozenset(),
        target_track="governance",
    )
    gaps = gap_analysis(profile, roadmap, load_skill_categories())
    assert all(g.status == "missing" for g in gaps)
    assert len(gaps) == len(roadmap.typical_skills)

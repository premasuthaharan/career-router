from app.catalog import V0_TRACKS
from app.fit_quiz import load_fit_quiz_questions, score_quiz


def test_loads_eight_questions_each_with_one_option_per_track():
    questions = load_fit_quiz_questions()
    assert len(questions) == 8
    for q in questions:
        assert {o.track for o in q.options} == V0_TRACKS
        assert len(q.options) == len(V0_TRACKS)


def test_score_quiz_returns_single_track_with_clear_plurality():
    answers = {
        "daily_work": "technical_research",
        "proud_output": "technical_research",
        "focused_afternoon": "technical_research",
        "team_fit": "lab_safety",
    }
    assert score_quiz(answers) == ["technical_research"]


def test_score_quiz_returns_tied_tracks_in_fixed_order():
    answers = {
        "daily_work": "lab_safety",
        "proud_output": "technical_research",
        "focused_afternoon": "lab_safety",
        "team_fit": "technical_research",
    }
    assert score_quiz(answers) == ["technical_research", "lab_safety"]


def test_score_quiz_empty_answers_returns_empty_list():
    assert score_quiz({}) == []

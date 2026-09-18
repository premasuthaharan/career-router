from datetime import date

from app.resume_parsing import KeywordResumeParser

parser = KeywordResumeParser()


def test_matches_skills_by_label():
    result = parser.parse("I have used PyTorch and TensorFlow extensively, and know NLP.")
    assert "pytorch" in result.skills
    assert "tensorflow" in result.skills
    assert "nlp" in result.skills


def test_matches_skills_by_alias_not_just_label():
    result = parser.parse("Led red teaming exercises and worked on AI alignment research.")
    assert "red_teaming" in result.skills
    assert "alignment_theory" in result.skills


def test_skill_matching_is_word_bounded_not_substring():
    # "rl" is an alias for reinforcement_learning; must not match inside "girls".
    result = parser.parse("Organized outreach for girls in STEM programs.")
    assert "reinforcement_learning" not in result.skills


def test_no_recognizable_skills_returns_empty_tuple():
    result = parser.parse("A short note with no vocabulary matches at all.")
    assert result.skills == ()


def test_persona_grad_student_from_phd_candidate():
    result = parser.parse("PhD candidate researching interpretability at a university lab.")
    assert result.persona == "grad_student"


def test_persona_undergraduate():
    result = parser.parse("Undergraduate studying computer science.")
    assert result.persona == "undergraduate"


def test_persona_policy_professional():
    result = parser.parse("Policy analyst at a nonprofit focused on AI governance.")
    assert result.persona == "policy_professional"


def test_persona_swe_ml_engineer():
    result = parser.parse("Software engineer with five years building backend systems.")
    assert result.persona == "swe_ml_engineer"


def test_persona_none_when_no_phrase_matches():
    result = parser.parse("Enjoys hiking and painting on weekends.")
    assert result.persona is None


def test_years_experience_from_explicit_phrase():
    result = parser.parse("I have 7 years of experience in machine learning engineering.")
    assert result.years_experience == 7


def test_years_experience_takes_max_of_multiple_explicit_mentions():
    result = parser.parse("3 years of experience in policy, plus 6 years experience in law.")
    assert result.years_experience == 6


def test_years_experience_out_of_range_is_nulled():
    result = parser.parse("99 years of experience in everything.")
    assert result.years_experience is None


def test_years_experience_falls_back_to_earliest_year_mentioned():
    result = parser.parse("Software engineer since 2015 at various startups.")
    assert result.years_experience == date.today().year - 2015


def test_years_experience_none_when_nothing_to_infer():
    result = parser.parse("A resume with no dates or experience phrases.")
    assert result.years_experience is None


def test_parse_combines_all_three_fields():
    result = parser.parse(
        "PhD candidate with 4 years of experience in interpretability and PyTorch."
    )
    assert result.persona == "grad_student"
    assert result.years_experience == 4
    assert "interpretability" in result.skills
    assert "pytorch" in result.skills

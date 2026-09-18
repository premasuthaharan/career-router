import json
from dataclasses import dataclass

import pytest

from app.resume_parsing import ClaudeResumeParser, ResumeParseError


@dataclass
class _FakeBlock:
    text: str


@dataclass
class _FakeMessage:
    content: list[_FakeBlock]


class _FakeMessages:
    def __init__(self, response_text: str) -> None:
        self._response_text = response_text

    def create(self, **kwargs):
        return _FakeMessage(content=[_FakeBlock(text=self._response_text)])


class _FakeClient:
    def __init__(self, response_text: str) -> None:
        self.messages = _FakeMessages(response_text)


def _parser_returning(payload: dict) -> ClaudeResumeParser:
    return ClaudeResumeParser(_FakeClient(json.dumps(payload)))


def test_valid_json_parses_into_filtered_profile():
    parser = _parser_returning(
        {
            "persona": "undergraduate",
            "years_experience": 2,
            "skills": ["ml_research", "python"],
        }
    )
    result = parser.parse("some resume text")
    assert result.persona == "undergraduate"
    assert result.years_experience == 2
    assert "ml_research" in result.skills


def test_unknown_persona_is_dropped_not_errored():
    parser = _parser_returning(
        {"persona": "astronaut", "years_experience": 1, "skills": []}
    )
    result = parser.parse("resume")
    assert result.persona is None


def test_unknown_skills_are_dropped_not_errored():
    parser = _parser_returning(
        {
            "persona": "undergraduate",
            "years_experience": 0,
            "skills": ["ml_research", "underwater_basket_weaving"],
        }
    )
    result = parser.parse("resume")
    assert "ml_research" in result.skills
    assert "underwater_basket_weaving" not in result.skills


def test_out_of_range_years_experience_is_nulled():
    parser = _parser_returning(
        {"persona": "undergraduate", "years_experience": 999, "skills": []}
    )
    result = parser.parse("resume")
    assert result.years_experience is None


def test_negative_years_experience_is_nulled():
    parser = _parser_returning(
        {"persona": "undergraduate", "years_experience": -5, "skills": []}
    )
    result = parser.parse("resume")
    assert result.years_experience is None


def test_missing_years_experience_is_none():
    parser = _parser_returning({"persona": "undergraduate", "skills": []})
    result = parser.parse("resume")
    assert result.years_experience is None


def test_malformed_json_raises_resume_parse_error():
    parser = ClaudeResumeParser(_FakeClient("not json at all"))
    with pytest.raises(ResumeParseError):
        parser.parse("resume")

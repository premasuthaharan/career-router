"""R14: an 8-question fit quiz that routes "unsure" intake users to one of the v0
tracks (docs/spec.md:93, :119, :172). Purely deterministic — tallies which track the
user picked most often, no LLM, no network call. Content lives as YAML
(catalog/fit_quiz.yaml), same convention as app/catalog.py's roadmaps/programs.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import yaml

from app.catalog import CATALOG_DIR, V0_TRACKS

# Fixed order so tie results are always reported the same way.
_TRACK_ORDER = ("technical_research", "lab_safety", "governance")


@dataclass(frozen=True)
class FitQuizOption:
    track: str
    text: str


@dataclass(frozen=True)
class FitQuizQuestion:
    id: str
    text: str
    options: tuple[FitQuizOption, ...]


def load_fit_quiz_questions() -> list[FitQuizQuestion]:
    raw = yaml.safe_load((CATALOG_DIR / "fit_quiz.yaml").read_text())
    questions = []
    seen_ids: set[str] = set()
    for q in raw["questions"]:
        if q["id"] in seen_ids:
            raise ValueError(f"fit_quiz.yaml: duplicate question id '{q['id']}'")
        seen_ids.add(q["id"])
        options = tuple(FitQuizOption(track=o["track"], text=o["text"]) for o in q["options"])
        tracks = {o.track for o in options}
        if tracks != V0_TRACKS:
            raise ValueError(
                f"fit_quiz.yaml: question '{q['id']}' must have exactly one option per "
                f"v0 track {sorted(V0_TRACKS)}, got {sorted(tracks)}"
            )
        questions.append(FitQuizQuestion(id=q["id"], text=q["text"], options=options))
    return questions


def score_quiz(answers: dict[str, str]) -> list[str]:
    """answers: question id -> chosen track. Returns every track tied for the most
    picks, in a fixed order — usually one, but reported honestly when tied rather
    than arbitrarily broken."""
    tally = Counter(answers.values())
    if not tally:
        return []
    top = max(tally.values())
    return [t for t in _TRACK_ORDER if tally.get(t, 0) == top]

"""Gap analysis for the path page's second block (docs/spec.md:131, part of R2):
"skills the user has vs. skills common in the target track, shown as have / partial /
missing."

The spec doesn't define what "partial" means for a binary skill-tag model — profiles
just have a skill or don't, there's no proficiency level. Interpretation used here: a
typical skill is "partial" if the user lacks it directly but holds another skill from
the same catalog/skills.yaml category (e.g. having `tensorflow` counts as partial
toward `pytorch` — same category, adjacent tool), otherwise "missing".

Known limitation: catalog/skills.yaml's "ml_and_research" category is broad (16 tags
spanning everything from `pytorch` to `math_theory` to `research_writing`), so holding
any one skill in it currently grants "partial" toward all the others in that bucket.
This gets noisier the broader a category is. Worth revisiting — either splitting that
category further or replacing this heuristic once semantic similarity (R11) lands.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.catalog import Roadmap
from app.matching import Profile


@dataclass(frozen=True)
class SkillGap:
    skill: str
    status: str  # have | partial | missing


def gap_analysis(
    profile: Profile,
    roadmap: Roadmap,
    skill_categories: dict[str, str],
) -> list[SkillGap]:
    gaps = []
    for skill in roadmap.typical_skills:
        if skill in profile.skills:
            gaps.append(SkillGap(skill, "have"))
            continue

        category = skill_categories.get(skill)
        adjacent_skills_held = {
            s for s, c in skill_categories.items() if c == category and s != skill
        } & profile.skills

        gaps.append(SkillGap(skill, "partial" if category and adjacent_skills_held else "missing"))
    return gaps

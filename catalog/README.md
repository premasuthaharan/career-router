# Catalog

Hand-curated YAML that syncs to `roadmaps` and `opportunities` in Postgres. Edits go
through pull requests (CLAUDE.md, docs/spec.md:249-250) — nothing here is written by the
app at runtime.

- `skills.yaml` — the controlled skill vocabulary shared by profiles, opportunities, and
  roadmaps (docs/spec.md:191-192). Draft, needs review.
- `roadmaps/` — one file per persona × track, matching `roadmaps.stages` /
  `roadmaps.typical_skills` (docs/spec.md:228-234). v0 needs 12: undergrad, grad student,
  SWE/ML engineer, and lawyer/policy, each × technical_research, lab_safety, governance.
  `_template.yaml` shows the shape; it is not real content.
- `programs/` — one file per recurring program (SPAR, MATS, BlueDot, university groups,
  etc.), matching the `opportunities` columns for `recurring = true` listings
  (docs/spec.md:209-226, 343-353). `_template.yaml` shows the shape; it is not real
  content — do not seed it as-is.

**No fabricated program data.** Deadlines, URLs, and eligibility for real fellowships
must come from the program's own page or from a source maintainer, not be guessed
(docs/spec.md's own Week 0 milestone is "email source maintainers" before this is
populated). Skill IDs used in `required_skills` / `nice_skills` / `typical_skills` must
exist in `skills.yaml`.

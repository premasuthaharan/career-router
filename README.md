# AI Safety Career Router

Helps people move into AI safety work — from undergrad, grad school, engineering, law or
policy, toward technical safety research, safety roles at a lab, or AI governance. Given
where someone is and where they want to go, it returns the skill gap, the route people
usually take, and open programs tiered into what they can apply to now.

Pre-implementation. This repo currently holds the spec, the design system, and approved
mockups.

## Contents

```
CLAUDE.md              project instructions — read first
docs/spec.md           product spec: personas, matching, data model, API, milestones
design/DESIGN.md       the design system, explained
design/tokens.css      the same system as CSS custom properties
design/boards/         five approved mockups (reference only, not runnable)
```

## Getting started with Claude Code

```bash
cd career-router
git init && git add -A && git commit -m "Spec, design system, and mockups"
claude
```

Then something like:

> Read CLAUDE.md, docs/spec.md and design/DESIGN.md. Scaffold the Next.js frontend and
> FastAPI backend per the architecture section, then build the intake flow (R1) to match
> design/boards/Intake-Start.dc.html.

Build order that follows the spec's own week 1–3 plan:

1. Schema and the curated program catalog (YAML → Postgres)
2. Matching and tiering (R3), with the eval set from week 0
3. Path page (R2), then intake (R1)
4. Admin review queue (R8), freshness jobs (R5), feedback (R7)

## About the mockups

`design/boards/*.dc.html` are Design Component files from the canvas they were designed on.
They don't run standalone — treat them as visual reference with exact measurements, not as
code to port. `CLAUDE.md` explains how to read them and which route each becomes.

To edit them, open the canvas in Claude and re-export; don't hand-edit them here, or the
canvas and the repo will diverge.

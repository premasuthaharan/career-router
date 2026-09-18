# AI Safety Career Router — Product Spec

Status: Draft v0.1 · As of 2026-09-17

> The living version of this spec is a Claude doc. If you change scope here, change it
> there too, or the two will drift.

## Overview

The Career Router takes a person's current position and target track in AI safety and
returns a personalized path: the skill gap, staged next steps, and live opportunities
tiered to their level.

**Problem.** People entering AI safety face two failures. Job boards list everything at
once, so an undergrad scrolls past senior research roles and concludes there is no place
for them. Advice exists, but it is generic or scarce (1:1 advising has limited slots), so
people don't know which bridge step comes next.

**Thesis.** The missing layer is a *router*, not another board: a structured from → to
model that knows which opportunities are realistic now, which are one step up, and what
connects them.

**Differentiation.**

| Existing resource | What it does well | What the Router adds |
| --- | --- | --- |
| 80,000 Hours job board | Broad, curated listings | Filtering by the user's level and a path around each listing |
| AISafety.com | Map of jobs, events, courses, orgs | Personal sequencing: what to do first, second, third |
| aisafetycareers | Safety-specific listings | Gap analysis against the user's profile |
| 80,000 Hours advising | Deep human guidance | Always-on triage that sends people to advising better prepared |

The Router links out to every source and credits it. It aims to be a complement those
projects are glad exists.

## Goals and metrics

Success means users leave with a next step they can act on this month, and a meaningful
share act on it.

**Goals**

1. Give any user a credible path from their current role to a chosen safety track in under
   5 minutes.
2. Show opportunities matched to current level, with a one-line reason for each match.
3. Keep listings fresh: no expired or dead links on the path page.
4. Bring users back at the moments that matter, mainly fellowship deadlines.

**Non-goals (for now)**

- Replacing human career advising or making hiring predictions.
- Hosting applications or acting as a recruiter.
- Covering careers outside AI safety and governance.
- Paid tiers or employer-side features.

**Metrics**

| Metric | Definition | v0 target |
| --- | --- | --- |
| Intake completion | Started intake → saw path page | 70% |
| Match relevance | Share of shown matches rated "relevant" | 60% |
| Actionable outcome | Users who click out to at least one opportunity | 50% |
| Return rate | Users who return within 30 days | 25% |
| Self-reported applications | "Did you apply?" yes, at 30-day follow-up | 20% |
| Data freshness | Listings verified within the last 7 days | 95% |

## Users

The model has two axes: where a person starts (persona) and where they want to go (track).
v0 covers 4 personas × 3 tracks = 12 paths.

**Starting personas**

| Persona | Typical assets | Typical gaps | In v0 |
| --- | --- | --- | --- |
| Undergraduate | Time, coursework, flexibility | Research output, network | Yes |
| Grad student (MS/PhD) | Research skills, papers | Safety-specific framing, lab connections | Yes |
| Software / ML engineer | Engineering depth, shipping | Safety context, research taste | Yes |
| Lawyer / policy professional | Policy writing, institutional knowledge | Technical literacy, AI-specific network | Yes |
| Postdoc / faculty | Publication record, mentoring | Pivoting research agenda | v1 |
| AI lab employee (non-safety) | Frontier context, internal network | Internal transfer path | v1 |
| Politician / staffer | Legislative access | Technical grounding | v1 |
| Ops, comms, and other professionals | Management, writing, operations | Knowing where these roles exist | v2 |

**Destination tracks**

| Track | Example roles | In v0 |
| --- | --- | --- |
| Technical safety research | Alignment, interpretability, evals, control researcher | Yes |
| Safety at a frontier lab | Research engineer, safety team member, red-teamer | Yes |
| AI governance and policy | Government, think tank, lab policy team | Yes |
| Field-building and operations | Program manager, community lead | v1 |
| Security (infosec for AI) | Model-weight security, secure infrastructure | v2 |
| Unsure | Routed to a short fit quiz | v1 |

**Primary pilot user:** AISCI members, mostly undergraduates choosing between technical and
policy tracks.

## User flows

The core loop is intake → path page → click out → return for new matches and deadlines.

```mermaid
flowchart LR
  A[Landing] --> B[Intake:<br/>where you are]
  B --> C[Intake:<br/>where you want to go]
  C --> D[Constraints]
  D --> E[Path page]
  E --> F[Opportunity<br/>click-out]
  E --> G[Save profile]
  G --> H[Weekly digest<br/>+ deadline alerts]
  H --> E
```

### 1. Intake (target: under 3 minutes)

1. **Where you are:** persona, years of experience, skills from a checklist (ML, math,
   software, policy writing, research, security, ops, comms). Optional in v1: paste a
   resume or LinkedIn and confirm the extracted profile.
2. **Where you want to go:** one track, or "unsure" (v1 fit quiz).
3. **Constraints:** country, visa needs, remote/relocate, paid-only, full switch vs.
   part-time exploration.

No account is required to see a path. Saving requires sign-in.

### 2. Path page

One page, four blocks, top to bottom:

1. **Summary:** "Software engineer → safety at a frontier lab. Estimated 6–18 months."
2. **Gap analysis:** skills the user has vs. skills common in the target track, shown as
   have / partial / missing.
3. **Roadmap:** 3–5 stages (Learn → Build signal → Bridge role → Target role), each with
   2–4 concrete actions and linked resources.
4. **Opportunities, in three tiers:**
   - *Apply now:* within the user's current level.
   - *Stretch:* one level up; each shows what is missing.
   - *Later:* target-level roles, shown to make the destination concrete.

Each opportunity card shows title, org, type, location, deadline, source, "last verified"
date, and a one-line match reason. Users can mark a card as not relevant.

### 3. Ongoing use

- Weekly email digest of new "apply now" and "stretch" matches.
- Deadline reminders 14 and 3 days before saved fellowship deadlines.
- Roadmap checklist the user ticks off; progress shifts which opportunities appear.
- 30-day follow-up: "Did you apply to anything?" feeds outcome data.

## Requirements

P0 ships in v0, P1 in v1, P2 in v2.

| ID | Feature | Requirement | Priority |
| --- | --- | --- | --- |
| R1 | Intake | Multi-step form for persona, skills, track, constraints; state kept in the URL so paths are shareable | P0 |
| R2 | Path page | Summary, gap analysis, roadmap, tiered opportunities for all 12 v0 paths | P0 |
| R2a | Path page | Redesign the opportunity card (apply-now/stretch/later) for better visual hierarchy and scanability, once real usage shows where the v0 layout falls short | P1 |
| R3 | Matching | Hard filters + seniority tiering; rule-based ranking | P0 |
| R4 | Ingestion | Curated catalog of recurring programs (fellowships, courses, university groups) with approximate cycle windows; daily ingest of 2 permitted sources is optional | P0 |
| R5 | Freshness | Hide listings past deadline; show "last verified" on every card | P0 |
| R6 | Attribution | Every card links to and names its original source | P0 |
| R7 | Feedback | "Not relevant" button with optional reason | P0 |
| R8 | Admin | Internal page to review, edit, and re-tier normalized listings | P0 |
| R9 | Accounts | Email magic-link sign-in; saved profile and saved opportunities | P1 |
| R9a | Admin access | Gate `/admin/review-queue` behind an admin role on top of R9's sign-in. Read-only — editing program data still goes through YAML + PR, unchanged | P1 |
| R9b | Accounts | Replace Supabase's default magic-link email (R9) with a branded template — our sender domain, product name/logo once named, and copy that matches the app, instead of the generic, scam-looking Supabase default. If R13's notification emails end up sent via Supabase rather than Resend, bring those under the same branded templates too | P2 |
| R10 | Resume parsing | Upload PDF or paste text → editable structured profile | P1 |
| R10a | Resume parsing | Extend R10 to also accept PDF upload, once a mockup exists for the upload UI (today's approved mockup only shows "Paste CV instead") | P1 |
| R10b | Resume parsing | Layer an LLM-assisted pass on top of R10's keyword matching for the fields it handles poorly — persona inference and experience estimation — once real usage shows where deterministic parsing falls short | P2 |
| R11 | Semantic ranking | Embedding similarity blended into rank score | P1 |
| R12 | Match reasons | Rule-based one-line reason for every match, naming the closest matched skill and biggest gap — no LLM call | P1 |
| R12a | Match reasons | Layer an LLM-written version on top of R12's rule-based reasons for extra nuance, once real usage shows the rule-based phrasing is a limiting factor | P2 |
| R13 | Notifications | Weekly digest; deadline reminders at 14 and 3 days | P1 |
| R14 | Fit quiz | 8–10 questions routing "unsure" users to a track | P1 |
| R15 | More personas | Postdoc, lab employee, politician/staffer; field-building track | P1 |
| R16 | Transition stories | Anonymized, consented stories tagged by from/to | P2 |
| R17 | Outcome tracking | 30-day "did you apply / get in?" follow-up | P2 |
| R18 | Advisor handoff | Link to human advising with the user's profile summary | P2 |
| R19 | Accounts | Persist the full structured profile (intake answers plus resume-derived skills from R10) long-term on the account, so returning users skip re-entering it; continuously re-match the saved profile against new catalog listings and feed hits into the notification pipeline (R13) as "new opportunity for you" alerts | P2 |

**Non-functional**

- Path page loads in under 2 seconds at p95.
- Accessible to WCAG 2.1 AA; usable at 375px width.
- Resumes are processed and discarded; only the confirmed structured profile is stored.
- LLM spend under $50/month at 1,000 monthly users (normalization cached per listing).

## Data model

Five core tables in Postgres; one shared skill and seniority vocabulary ties profiles to
opportunities.

**Shared vocabularies**

- `track`: technical_research, lab_safety, governance, field_building, security
- `seniority`: 0 = no experience/student, 1 = early (0–2 yrs or MS), 2 = mid (PhD or 3–5
  yrs), 3 = senior (5+ yrs, independent research), 4 = lead/principal
- `skill`: controlled list of ~40 tags (e.g. `pytorch`, `ml_research`, `interpretability`,
  `policy_writing`, `legal_analysis`, `infosec`, `program_mgmt`)

```sql
create table profiles (
  id uuid primary key,
  user_id uuid null,            -- null for anonymous sessions
  persona text not null,
  years_experience int,
  seniority smallint not null,  -- derived, user-editable
  skills text[] not null,
  target_track text not null,
  country text, needs_visa bool, remote_only bool, paid_only bool,
  commitment text,              -- full_switch | exploring
  embedding vector(1024),
  created_at timestamptz default now()
);

create table opportunities (
  id uuid primary key,
  source text not null,          -- e.g. 80k, aisafety_com, curated
  source_url text unique not null,
  title text, org text,
  type text,                     -- job | fellowship | course | grant | event | volunteer
  tracks text[], seniority_min smallint, seniority_max smallint,
  required_skills text[], nice_skills text[],
  location text, remote bool, visa_sponsorship bool, paid bool,
  deadline date,                 -- exact date, when known
  recurring bool default false,  -- repeats each cycle (SPAR, MATS, BlueDot)
  cycle_window text,             -- approximate, e.g. 'fall SPAR apps: early September'
  is_bridge bool default false,
  description text, embedding vector(1024),
  status text default 'active',  -- active | expired | needs_review
  first_seen timestamptz, last_verified timestamptz,
  tier_confidence real           -- from the normalizer; low → admin review
);

create table roadmaps (
  id uuid primary key,
  persona text, track text,
  stages jsonb,                  -- [{name, duration, actions:[{text, resource_url}]}]
  typical_skills text[],         -- used for gap analysis
  version int, updated_at timestamptz
);

create table interactions (
  profile_id uuid, opportunity_id uuid,
  kind text,                     -- view | click | save | not_relevant | applied
  reason text, created_at timestamptz
);

create table stories (
  id uuid primary key,
  from_persona text, to_track text,
  summary text, steps jsonb, consented bool, published bool
);
```

Roadmaps and stories are hand-authored in YAML in the repo and synced to the database, so
edits go through pull requests.

## Matching

Matching is filter → tier → rank → explain; the LLM runs once per listing at ingestion,
never at request time — match reasons (R12) are rule-based, generated for every match.

```mermaid
flowchart LR
  P[Profile] --> F[Hard filters]
  O[Active listings] --> F
  F --> T[Tier by seniority]
  T --> R[Rank within tier]
  R --> X[Explain: rule-based reason]
  X --> V[Path page]
```

**1. Hard filters** (drop the listing if any fails)

- Track overlaps the user's target track.
- Location: remote, or in the user's country, or user will relocate.
- Visa: if the user needs one, listing sponsors or is remote-eligible.
- Paid-only preference respected.
- Status is active and deadline is today or later.

**2. Tiering** (user seniority = `s`)

| Tier | Rule |
| --- | --- |
| Apply now | `seniority_min ≤ s ≤ seniority_max` |
| Stretch | `seniority_min = s + 1`, or required-skill coverage between 50% and 80% |
| Later | `seniority_min ≥ s + 2`; cap at 5 shown |

**3. Ranking within a tier**

`score = 0.40·skill_coverage + 0.30·semantic_sim + 0.15·bridge_boost + 0.10·deadline_urgency + 0.05·freshness`

- `skill_coverage` = share of `required_skills` the user has (nice-to-haves count half).
- `semantic_sim` = cosine similarity of embeddings (v1; weight goes to skill coverage in
  v0).
- `bridge_boost` = 1 for fellowships and programs flagged as bridge steps for this persona.
- `deadline_urgency` = rises as the deadline nears, 0 beyond 60 days.
- Listings a user marked "not relevant" are removed; after 20+ reports, a listing's tags go
  to admin review.

**4. Explanations.** A rule-based reason for every match (`reason_for()`, R12), naming at
most one matched strength and one gap — no LLM call, so it isn't capped to the top 20 or
cached by profile hash the way an LLM version would need to be. Layering an LLM-written
version on top is deferred (R12a) until real usage shows the rule-based phrasing is a
limiting factor.

**Evaluation.** A labeled set of 50 hand-built profiles × their ideal top 10 matches,
scored with precision@10 before each ranking change.

## Ingestion

A daily pipeline pulls from permitted sources, normalizes each new listing once with an
LLM, and expires stale ones; nothing is scraped without the source's OK.

```mermaid
flowchart LR
  S[Sources] --> Fe[Fetch]
  Fe --> D[Dedupe]
  D --> N[LLM normalize]
  N --> Q{Confidence<br/>≥ 0.7?}
  Q -->|yes| DB[(Active)]
  Q -->|no| AR[Admin review]
  AR --> DB
  DB --> E[Expire + link check]
```

**Sources and access plan** (permissions to confirm before v0)

| Source | Content | Access method | Status |
| --- | --- | --- | --- |
| 80,000 Hours job board | Jobs across safety and policy | Ask maintainers for a feed; else check terms before any fetch | To request |
| AISafety.com | Jobs, events, courses | Ask for export or API | To request |
| aisafetycareers | Safety-specific jobs | Ask maintainers | To request |
| Lab careers pages | Lab safety and policy roles | Public ATS job-board endpoints where offered (e.g. Greenhouse, Lever) | Check per lab |
| Fellowships (MATS, SPAR, ERA, LASR, Horizon, BlueDot, etc.) | Bridge programs, cohorts, deadlines | Hand-curated YAML, reviewed monthly | Curate |

**Steps**

1. **Fetch:** one adapter per source, returning raw title, org, URL, description, location,
   posted date.
2. **Dedupe:** exact match on canonical URL, then fuzzy match on (org, normalized title)
   above 0.9 similarity.
3. **Normalize:** Claude with a JSON schema returns type, tracks, seniority range, required
   and nice skills (from the controlled list), remote, visa, paid, deadline, and a
   confidence score. Prompt includes 10 labeled examples.
4. **Route:** confidence ≥ 0.7 goes live; lower goes to the admin queue.
5. **Embed:** compute listing embedding on insert.
6. **Maintain:** mark expired past deadline or when absent from the source for 3
   consecutive runs; weekly HEAD check on URLs, 404s go to review.

**v0 scope: recurring programs first.** The earliest versions rely mainly on programs that
repeat on a predictable cycle, such as SPAR, MATS, BlueDot courses, and university AI
safety group membership, rather than one-off permanent roles at orgs. These change slowly,
so a hand-curated catalog stays accurate without a scraping pipeline.

- Deadlines can be approximate cycle windows (e.g. "fall SPAR applications open in early
  September") instead of exact dates; the card shows the window and links to the program
  page for the exact date.
- Deadline reminders fire at the start of a window when no exact date is set.
- Permanent positions from job boards and lab careers pages join in v1, once source access
  is confirmed.

**Scheduling.** GitHub Actions cron at 06:00 UTC daily; failures post to a Discord or Slack
channel.

## Architecture

A Next.js frontend talks to a FastAPI service over Supabase Postgres with pgvector;
ingestion runs as separate Python workers.

```mermaid
flowchart LR
  U[Browser] --> W[Next.js<br/>Vercel]
  W --> A[FastAPI<br/>Render / Fly]
  A --> DB[(Supabase Postgres<br/>+ pgvector)]
  A --> L[Claude API]
  I[Ingest workers<br/>GitHub Actions] --> DB
  I --> L
  A --> M[Email<br/>Resend]
```

| Layer | Choice | Why |
| --- | --- | --- |
| Frontend | Next.js + Tailwind | SSR for shareable path pages; fast to build |
| API | FastAPI (Python) | Same language as ingestion and ML code |
| Database | Supabase Postgres + pgvector | Auth, database, and vectors in one service |
| LLM | Claude | Listing normalization; resume parsing (R10b, deferred — v0/v1 uses deterministic keyword matching); match reasons stay rule-based (R12), an LLM-written version is deferred (R12a) |
| Embeddings | One hosted embedding model, 1024 dims | Consistent across profiles and listings |
| Jobs | GitHub Actions cron | Free, versioned, easy to debug |
| Email | Resend (or similar) | Digests and deadline reminders |
| Analytics | PostHog | Funnel and feedback events |

**API endpoints**

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/profiles` | Create profile from intake; returns profile id |
| POST | `/profiles/parse` | Resume text/PDF → draft structured profile (v1) |
| GET | `/paths/{profile_id}` | Summary, gap analysis, roadmap, tiered matches |
| GET | `/opportunities` | Filterable listing search |
| POST | `/interactions` | Log click, save, not_relevant, applied |
| GET | `/me/saved` | Saved opportunities (auth) |
| PATCH | `/admin/opportunities/{id}` | Edit tags, tier, status (admin) |
| GET | `/admin/review-queue` | Low-confidence listings (admin) |

## Milestones

v0 is a 3-week build ending in an AISCI pilot; v1 and v2 follow only if pilot metrics clear
the targets above.

| Phase | Length | Scope | Exit criteria |
| --- | --- | --- | --- |
| Week 0: groundwork | 1 week | Email source maintainers; write 12 roadmaps; build 50-profile eval set | 2 sources approved; roadmaps reviewed by 2 people in the field |
| v0 build | 3 weeks | R1–R8 | All 12 paths render with ≥ 5 apply-now matches |
| AISCI pilot | 2 weeks | 20–30 members; 15-minute user interviews | Match relevance ≥ 60%; list of top 5 fixes |
| v1 | 4 weeks | R9–R15, R9a, R2a, R10a | Public launch; 500 profiles in the first month |
| v2 | Ongoing | R16–R19, R10b, R9b, R12a | Outcome data from 100+ users |

**Week-by-week (v0)**

- [ ] Week 1: schema, source adapters, normalization prompt, admin review page
- [ ] Week 2: intake flow, matching and tiering, path page
- [ ] Week 3: freshness jobs, feedback button, analytics, polish, deploy

## Risks and open questions

The biggest risks are data access and advice quality, not engineering.

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Sources decline data access | Thin listings | Lean on lab ATS feeds and curated fellowships; partner rather than scrape |
| Seen as duplicating existing boards | Community friction | Credit and link every source; share tagged data back if useful |
| Wrong seniority tags | Discouraging or irrelevant matches | Confidence threshold, admin queue, user reports |
| Stale or dead listings | Loss of trust | Daily expiry, weekly link checks, visible "last verified" |
| Roadmaps read as guarantees | Poor career decisions | Frame as common paths; link to human advising; review by practitioners |
| Resume privacy | User harm | Parse and discard; store only confirmed fields; clear privacy notice |
| Maintenance burden after launch | Tool decays | Keep curation in YAML with PRs; recruit AISCI contributors |

**Open questions**

- [ ] Should v0 require no sign-in at all, with saving deferred to v1?
- [ ] Is 0–4 the right seniority scale, or should policy tracks use a separate scale?
- [ ] Which two sources are most likely to grant access first?
- [ ] Who reviews the policy-track roadmaps (a practitioner outside AISCI)?
- [ ] Name and domain for the product.

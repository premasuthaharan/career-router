# AI Safety Career Router

A "from → to" career router: someone says where they are and where they want to go in AI
safety, and gets back a gap analysis, a staged route, and open programs tiered into
apply-now / stretch / later.

## Read these first

- `docs/spec.md` — the product spec. Personas, tracks, matching rules, data model, API
  surface, milestones. When something here and the spec disagree, the spec wins.
- `design/DESIGN.md` — the design system, in prose.
- `design/tokens.css` — the same system as CSS custom properties. Import it; don't
  hand-write hex values.
- `design/boards/` — five approved mockups. See "Working from the mockups" below.

## Stack

| Layer | Choice |
| --- | --- |
| Frontend | Next.js (App Router) + Tailwind |
| API | FastAPI (Python) |
| Database | Supabase Postgres + pgvector |
| LLM | Claude, for listing normalization and match reasons |
| Jobs | GitHub Actions cron |
| Email | Resend |

## Working from the mockups

`design/boards/*.dc.html` are **Design Component files**, not runnable pages. They only
render inside the design canvas they came from. Do not try to serve them, import them, or
run them, and do not copy `<x-dc>`, `<helmet>`, `DCLogic`, `$preview` or `support.js` into
app code.

What they are good for: every measurement in them is real. Take the layout, spacing, type
sizes, border weights, and copy straight from the markup, and rebuild as React components
with Tailwind classes mapped to the tokens.

Board → route:

| Board | Becomes |
| --- | --- |
| `Intake-Start.dc.html` | `/intake` step 1 |
| `Intake-Destination.dc.html` | `/intake` step 2 |
| `Path-Page.dc.html` | `/path/[profileId]` |
| `Mobile-Path.dc.html` | the same route at 390px |
| `Admin-Review.dc.html` | `/admin/review-queue` |

## Rules that aren't obvious from the code

- **Tiering is the product.** Never render an ungrouped list of opportunities. Every
  opportunity appears under apply-now, stretch, or later, and carries a one-line reason.
- **Recurring programs first.** v0 runs on a hand-curated catalog of programs that repeat
  on a cycle (SPAR, MATS, BlueDot, university groups), not one-off job postings. Deadlines
  are approximate windows (`cycle_window`, e.g. "opens early September"), and the card
  links out for the exact date. Don't build the scraping pipeline before the catalog.
- **Attribution is non-negotiable.** Every listing shows its source and links back to it.
- **Freshness is visible.** Every card shows a "last verified" age. Expired listings are
  hidden, not greyed out.
- **Roadmaps are descriptions, not promises.** Copy says what people commonly did. Never
  imply a guarantee, and keep the link to human advising on the path page.
- **Accessibility.** WCAG 2.1 AA. Real `<button>`, `<a href>`, `<input>` + `<label>` —
  never a click handler on a div. 44px minimum touch targets. Works at 375px.
- **Privacy.** Resumes are parsed and discarded; only the confirmed structured profile is
  stored. Say so in the UI where the upload happens.

## Conventions

- Seniority is an integer 0–4. The scale is defined in the spec; don't invent levels.
- Skills are tags from one controlled vocabulary shared by profiles and opportunities.
  Adding a skill means adding it to that list, not free-texting it.
- LLM normalization runs **once per listing at ingestion**, never per user request. Match
  reasons run on the top 20 only, batched, and are cached by (profile hash, listing id).
- Curated content (roadmaps, the program catalog, transition stories) lives as YAML in the
  repo and syncs to the database, so edits go through pull requests.

## Placeholders

The product has no name yet. The wordmark reads `[PRODUCT NAME]` throughout. Don't invent
one — leave the placeholder until it's decided.

All listing data in the mockups is sample data for layout. None of it should be seeded into
the database.

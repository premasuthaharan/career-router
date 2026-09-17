# Design system

Two hues, heavy display type, hard edges. The values live in `tokens.css`; this file is the
reasoning, so you can extend the system to screens the mockups don't cover.

## The palette

Butter yellow and dusty periwinkle, with warm/cool contrast doing the work that a third
accent colour usually does. There is deliberately **no black and no neutral grey** — the
darks (`--ink`, `--ink-body`) and the muted tones (`--text-muted`, `--text-faint`,
`--rule-dashed`) are all mixed from the blue. That single constraint is most of why the UI
reads as intentional. Don't add a third hue for status, severity, or anything else.

Contrast trap: periwinkle on butter is 3.9:1 and fails AA. On butter bands, any blue text
must be `--indigo` or darker.

## Type

- **Archivo Black**, uppercase, negative tracking, for display and for big numerals.
- **Plus Jakarta Sans** for everything else — 400 body, 600 emphasis, 800 for labels and
  buttons.
- **Caveat** for handwritten annotation. One per page at most; currently the "you are
  here" marker on the route.

The scale is intentionally wide: a 54px headline sits next to a 10px letterspaced label.
Narrowing that gap is the fastest way to make this look generic again.

## Layout

**Full-bleed colour bands**, not cards floating on a uniform ground. A page alternates:
butter hero → cream section → solid periwinkle section → cream section → butter footer.
The bands give the page rhythm and let cards be used sparingly, where they mean something.

**Asymmetry over equal grids.** Uneven column splits (740 + 356, or a growing left column
against a fixed 440 right rail) rather than three equal columns.

**Hard edges.** 2px borders, pill shapes, no shadows, no gradients. Radii vary by role —
pills for anything interactive or badge-like, 8–12px on rectangles — rather than one
uniform radius on everything.

## Recurring components

**Stat block** — a big Archivo numeral over a tiny uppercase label. Used for the gap
analysis (3 / 2 / 3), the path summary (12–24 months, 3 of 7 skills), and the admin
counters. Either filled periwinkle, filled butter, or dashed outline; those three weights
are how the three gap states are distinguished.

**Numbered route pill** — a full-width pill with a circled `01`–`04`, a title and duration,
inline checkboxes, and a status at the right end. The current stage is butter-filled with a
3px indigo border; completed and upcoming stages are cream-filled; the target stage is a
dashed outline with no fill.

**Opportunity card** — title, type badge, an uppercase meta line, a filled match-reason box,
and a right rail holding the deadline pill, the verified age, the outbound link, and a
quiet "not relevant" button. The three tiers differ by fill and border style, per
`tokens.css`.

**Deadline pill** — indigo fill with butter text when the window is near; outlined when it's
rolling. This is the loudest element on a card and should stay rare.

## Extending it

When you build a screen the mockups don't cover:

1. Decide which bands it needs before you place anything.
2. Use weight and fill to signal importance, not new colours.
3. Keep every dark and every grey mixed from the blue.
4. Check blue-on-butter contrast before shipping any new text colour.

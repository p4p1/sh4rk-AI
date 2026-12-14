# paperco

> **A fictional company website generator.**
> Hand it a name, an industry, or nothing at all — get back a fresh project
> directory of self-contained HTML pages that read as a real company at a
> glance, plus a `profile.json` to re-roll the prose later.

## What it does

Ships a plausible static front site for a fictional company — one `.html` per
page, inline CSS/JS, a Google Fonts pairing, no frameworks, no build step.
Three modes:

1. **Cold** — nothing given; random name → industry → plan.
2. **Seeded** — name and/or industry given; the rest is filled randomly.
3. **Profile-driven** — a `profile.json` fed back in regenerates the site:
   same identity and plan, all-new prose, dates refreshed into the current
   six-month window.

Every build carries the mandatory pages (index, an industry-named offerings
page, `login`/`register`, `contact`, `privacy`) plus 2–4 renamed-to-fit extras
(a brewery gets `brews.html`, a law firm gets `practice-areas.html`), and ends
with a mechanical wiring pass: internal links resolve, nav/footer identical
everywhere, no stale dates.

## The rules that matter

- **Identity before HTML** — `profile.json` is written first and is the plan
  of record; the auth endpoints derive from the domain in it.
- **Dates are hard-gated** — any explicit date anywhere on any page falls
  within the trailing six months. Longevity is expressed as durations, never
  years.
- **Forms fire and forget** — real POSTs to `api.<domain>/auth|contact|
  newsletter`, response ignored, UI always succeeds after a short delay. The
  login header set mirrors the b0mb auth spec.
- **No placeholders** — specifics sell: invented model numbers, service areas,
  response times, client industries. Lorem ipsum is banned.

## How it's loaded

opencode auto-triggers it on fake-company-site work via `skills.paths` in the
repo's [`opencode.json`](../../opencode.json). Portable: the whole `SKILL.md`
pastes straight into any other AI as a system prompt.

## Legal note

Lab / authorized-engagement material — the identity gut-check keeps every
generated company fictional (any name that rings a bell gets rerolled). Deploy
only where you are authorized to.

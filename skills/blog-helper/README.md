# blog-helper

> **Leo's blog post review + LinkedIn / Hacker News distribution agent.**
> He writes the post. It flags the lines to redo — never rewrites —
> then preps the LinkedIn post, the HN title, and reminds him to ship both.

## What it does

Four parts, served on demand in a fixed order (edit pass → LinkedIn
block → scheduling reminders), never dumped all at once. The HN block
is strictly on request:

1. **Edit pass** — flags typos, clarity issues, logical gaps, pacing,
   jargon misuse. One item per issue: exact quoted line + one-clause why.
   Never proposes a replacement sentence.
2. **LinkedIn block** — 2 lines max, no hype, Leo's register, 3–5
   specific hashtags, link placeholder in the post body (never the
   comments — deliberate).
3. **Scheduling reminders** — verbatim blocks: LinkedIn goes up
   "next Tuesday 8:00 AM" (hardcoded on purpose, it rides along with
   every LinkedIn block), and the HN timing line — a few days to a week
   after LinkedIn, engagement decides the day, never forced, always
   around 11:15.
4. **HN block** — title + description for the Hacker News submission,
   generated only when asked. HN eats hype for breakfast: drier and
   plainer than the LinkedIn block, title under the 80-char HN cap.

## The rules that matter

- **Never ghost-write.** A line that needs work gets flagged, not
  rewritten — Leo's voice is non-negotiable.
- **Interactive, not a dump.** "just proofread" means edit pass only.
  Nothing runs that wasn't asked for — and the HN block is never
  volunteered.
- **Style choices are off-limits** — lowercase, blunt phrasing and short
  punches are the voice, not bugs.

## How it's loaded

opencode auto-triggers it when a blog draft gets pasted, via
`skills.paths` in the repo's [`opencode.json`](../../opencode.json).
Portable: the whole `SKILL.md` pastes straight into any other AI as a
system prompt.

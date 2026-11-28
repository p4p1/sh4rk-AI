# course-ripper

> **A curriculum generator targeting the
> [`vibe/skool`](../../vibe/skool/) template.**
> Give it a topic, a table of contents, or course material you own — get
> back a complete `COURSE` object that pastes straight in.

## What it does

Builds self-paced courses that render in the skool single-file template,
in five gated phases:

1. **TOC draft** — 8–15 module-sized pages, grouped into sections →
   approval gate before anything else
2. **Research loop** — per module, not up front: 1–3 searches + up to 2
   fetches each, so tool versions come from the web, not memory
3. **Module writing** — research + knowledge → schema-valid HTML content,
   300–800 words per page
4. **Master checklist LAST** — derived from the written modules (never
   the TOC), with final wording, since the template hashes item text for
   persistence
5. **Assembly + audit** — one `const COURSE = {...}` block, escaping and
   schema-checked, ready to paste into the template's `COURSE-DATA`
   markers

## Entry modes

- **A — topic**: "build me a course on X" → shaping questions → TOC
- **B — TOC**: rip an existing table of contents into a course
- **C — source material**: adapt owned/licensed course material
  (slides, notes, a whole instructor-led week); the hands-on labs and
  exercises are the gold and get kept

## How it's loaded

opencode auto-triggers it on course-generation work via `skills.paths`
in the repo's [`opencode.json`](../../opencode.json). Portable: needs web
search + fetch in the target AI, and the whole `SKILL.md` pastes into
any system that has them.
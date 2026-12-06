# ttp-card-generator

> **A card generator for any pentest TTP knowledge vault.**
> Hand it a technique title, a CTF write-up, or a vulnerability write-up,
> get back a deduped, template-clean card that drops straight into the
> vault section.

## What it does

Turns a title or a write-up into one card, built in a fixed order —
classify → dedupe → research → generate → post-process — because a card
drafted before the duplicate check is a hallucinated duplicate:

- **Classify** against the vault's own folder structure and vocabulary
  (discovered at run time, no assumed layout)
- **Dedupe** by grepping the section first — an existing covering card
  triggers **merge mode** (platform-split exploit sections, nothing deleted)
  instead of a near-duplicate card
- **Research** what it doesn't know (title-only input): check-if-vulnerable
  commands and report-snippet material from fetched sources only
- **Generate** from one of three templates, fetched at run time from this
  repo so the skill stays a single portable file

## The rules that matter

- **Anti-hallucination**: no invented URLs, IDs, commands or version
  numbers — everything command-shaped comes from the write-up or a fetched
  source, or gets flagged `[unverified]` / `<to fill — not found>`
- **Title-only input stops at the exploit section**: sources can verifiably
  describe and detect a weakness, but an exploit chain fabricated from a
  title alone is the hallucination risk
- **Harvest hygiene**: `bash`/`powershell` fences stay single-line runnable,
  engagement-specific values become `$PLACEHOLDERS`, CTF context gets
  stripped
- **`status: In progress`** on every generated card — fresh content awaits
  the user's review, never ships as Done

## The templates

The three card shapes (technique / recon / tool) live in
[`templates/notes/`](../../templates/notes/) and are pulled by raw GitHub
URL from the `SKILL.md` — anyone using the skill just points their AI at it,
no local checkout needed:

- https://github.com/p4p1/sh4rk-AI/raw/main/templates/notes/technique-card.md
- https://github.com/p4p1/sh4rk-AI/raw/main/templates/notes/recon-card.md
- https://github.com/p4p1/sh4rk-AI/raw/main/templates/notes/tool-card.md

## How it's loaded

opencode auto-triggers it on card-generation work via `skills.paths` in
the repo's [`opencode.json`](../../opencode.json). Portable: the whole
`SKILL.md` pastes straight into any other AI as a system prompt.

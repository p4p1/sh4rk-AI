# fl3xsec

> **A pentest session diagram builder targeting the
> [`vibe/fl3xsec`](../../vibe/fl3xsec/) template.**
> Paste it terminal scrollback — any tools — get back a `SESSION`
> object that renders as network, attack-chain, kill-chain and timeline
> diagrams.

## What it does

Reduces raw command output to a tool-agnostic data contract in five
gated phases:

1. **Segment scrollback** — every command invocation becomes an
   evidence-carrying `commands[]` entry (verbatim raw, trimmed of
   terminal noise only)
2. **Extract entities** — the generic contract: five questions (hosts?
   services? operator? actions? privilege movement?) applied to any
   tool's output, no per-tool branching anywhere
3. **Synthesize structure** — edges from actions, kill chains derived
   last from actual privilege progression, each step citing its
   proving command
4. **Approval gate** — entity/edge/chain tables for review before any
   JS object is written
5. **Merge + verify** — one `const SESSION = {...}` block, audited
   against the embedded raw (quote-existence), shipped at zero draft
   warnings

## The rules that matter

- **Anti-hallucination**: every host IP and port must literally appear
  in the pasted output — the template amber-chips anything that
  doesn't; `[VERIFY]` for honest uncertainty
- **Redaction at parse time**: credential values become
  `[REDACTED_SECRET]` the moment they're extracted, usernames and
  hostnames survive
- **The LLM never draws**: the deliverable is data, never SVG/canvas
  code — the 2024 proof of concept drew with eval'd model code, and
  this skill exists to replace that failure mode

## How it's loaded

opencode auto-triggers it on session-diagram work via `skills.paths` in
the repo's [`opencode.json`](../../opencode.json). Portable: the whole
`SKILL.md` pastes straight into any other AI as a system prompt — it
needs no web access, just the template's raw GitHub link for the
schema's home.

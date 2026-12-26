# fl3xsec

*It cost me 85% of my GLM-5.3 subscription to vibecode!*

Single-file HTML engine that turns pentest session scrollback into
diagrams. It is the presentation half of the
[`skills/fl3xsec`](../../skills/fl3xsec/) skill: the skill parses raw
command output (any command, any tool) into a structured `SESSION`
object, fl3xsec lays that object out as engine-generated SVG —
timeline, network diagram, attack chain, kill chain — with a theme
picker and the raw evidence embedded for audit.

The idea is from 2020, the first proof of concept from 2024 (an LLM
drawing on a `<canvas>` through `eval`'d one-liners). This is the real
thing: **the LLM never draws.** It reduces scrollback to data; a
deterministic engine does the pixels. Any command works because the
data model is tool-agnostic — hosts, services, credentials, events,
edges — not because someone wrote a parser per tool.

One file, zero dependencies, works from `file://` offline.

## Why

The 2024 PoC asked ChatGPT to emit canvas-drawing JavaScript from
nmap/metasploit output and `eval` it. Fun, fragile, and unthemeable —
and it only ever worked for the two tools the prompt hard-coded. The
remake inverts the responsibility the same way dossier inverted
report-writer's Mermaid charts:

- **Any command support comes from the data model, not tool tags.**
  There is no `if tool == nmap` anywhere. Hosts and services justify a
  network diagram, exploitation edges justify an attack chain,
  privilege-progression chains justify a kill chain — the engine picks
  tabs from what the data contains, so a tool nobody anticipated
  renders fine as long as its output can be reduced to entities.
- **Everything is themeable because everything is SVG + CSS
  variables.** The THEME BLOCK uses the same eight variables as
  dossier — palettes copy-paste between the two.
- **The raw evidence travels with the diagrams.** Every parsed fact is
  checked against the embedded raw output (quote-existence): a host IP
  or port that appears in no pasted output gets an amber draft chip at
  the exact spot. Parsed facts that hallucinate get caught before the
  client is.
- **The layout is rigid by construction.** Arrows route orthogonally
  through reserved empty lanes (the corridor and the column gutters) —
  no path ever crosses a box, whatever the data. Every SVG string is
  fitted to its box by estimated glyph width before it's emitted, so
  text can't overflow. And because "by construction" deserves a
  receipt, a **geometry audit** registers each emitted text's bounding
  box against each drawn box and warns the moment anything overlaps —
  a layout regression becomes a draft warning on the toolbar, not a
  client-visible mess.
- **Text stays text.** Nodes are SVG text, the layout is
  deterministic, and the only edit surface is one data block — an AI
  can regenerate the session without touching the engine.

## Requirements

- A browser. That's it. No server, no build step, no fonts fetched, no
  CDNs. If you can open the file, you can ship the diagrams.

## Usage — shipping a session

1. **Copy** `template.html` to `session-<client>.html`.
2. **Parse the scrollback** with the
   [`fl3xsec`](../../skills/fl3xsec/) skill — paste it the raw command
   output (any tools, any order). The skill gates the parsed
   entities/edges/chains behind your review before anything renders.
3. **Merge into the data block.** Replace everything between the
   `FL3X-DATA:START` / `FL3X-DATA:END` markers with the `SESSION`
   object the skill produced.
4. **Fix the amber.** Draft chips (screen only) mark dangling refs,
   duplicate IPs, facts missing from the raw evidence, reverse
   payloads without a callback address, chain steps without
   provenance. The toolbar counts them; fix or `[VERIFY]` them.
5. **Theme, export.** Pick a palette in the draft toolbar (or
   hard-code `data-theme` on the `<html>` tag — that's what ships),
   then print to PDF if you need paper: A4 landscape, background
   graphics on. Every diagram lands on its own page in print; the
   toolbar and warnings hide.

## The SESSION object — schema

| Field | What it is |
|---|---|
| `meta` | `title`, `client`, `operator`, `date`, `note` — the header grid |
| `commands[]` | chronological tool runs: `id`, `tool`, `command`, `summary`, `hosts[]` (provenance refs), `raw` — the verbatim output the audit checks against |
| `hosts[]` | `id`, `ip`, `hostname`, `os`, `domain`, `services[{port, proto, service, version}]` |
| `actors[]` | operator boxes (left column): `id`, `label`, `ip`, `kind` |
| `edges[]` | relationships: `from`/`to` (actor or host ids), `kind` (`scanned` \| `exploited` \| `authenticated` \| `connects`), `label`, `payload`, `via`, `command` (provenance) |
| `chains[]` | privilege progression stories: `title`, `steps[{label, host, event, privilege}]` — privilege ∈ `recon`, `foothold`, `user`, `local-admin`, `lateral`, `domain-admin` |

Tab selection is derived, never declared: hosts → network diagram,
exploit/auth edges → attack chain, chains → kill chain, commands →
timeline + evidence. A reverse payload on an edge draws the dashed
callback arrow automatically, and the attack chain carries its label
data in a color-keyed numbered legend under the diagram — colored
dots and text matching their arrows, no text ever rides a line.

Conventions:
- `[REDACTED_SECRET]` in raw output renders as a black redaction bar —
  credentials go in redacted, usernames/hostnames/ports stay.
- `[VERIFY]` renders as an amber chip — honest uncertainty instead of
  a confident wrong fact.
- All refs must resolve; dangling ones get amber outlines plus a
  warning line in the pane.

## Theming

Same grammar as dossier: all colors live in the **THEME BLOCK** at the
top of the CSS, four presets ship (`navy`, `charcoal`, `oxblood`,
`forest`), the draft toolbar hot-swaps them while you draft, the
`data-theme` value in the file is what ships. To add a corporate
palette: copy a preset block, rename the `data-theme` value, adjust
the eight variables, add the name to `THEMES` in the engine.
Privilege and severity colors are deliberately not themeable —
domain-admin red means the same thing in every session.

## Operational notes

- The engine is generic and never needs touching: content merges only
  ever replace the `SESSION` object between the markers — same grammar
  as skool's `COURSE-DATA` and dossier's `REPORT-DATA`.
- The theme choice persists in `localStorage` while drafting; it does
  not affect what ships (that's `data-theme` in the file).
- The demo session inside the template is the 2024 proof of concept's
  own data — the real nmap scan of `mail01.tricky.com` and the
  EternalBlue metasploit run it was tested with, plus a small
  lab kill chain — so the file documents itself. Replace it wholesale.
- Verification is mechanical: `chromium --headless --dump-dom` and
  assert on the rendered region between the `fl3x-render-start` /
  `fl3x-render-end` markers (the body carries a `data-warnings`
  count — the demo ships with zero). Grep the region, never the full
  dump: it serializes the engine's own script source too.
- Everything is client-side: the session never leaves the machine it
  was merged on.

## Legal

The template is just a template. The content you put in it is your
responsibility — authorized engagements only, and keep the redaction
rules from the fl3xsec skill when you merge.

# dossier

*It cost me 0.50$ to vibecode!*

Single-file HTML template that houses pentest reports. It is the
presentation half of the [`skills/report-writer`](../../skills/report-writer/)
skill: report-writer generates the content (executive summary, scope,
technical findings, appendixes), dossier makes it look like an actual
consultancy deliverable — branded cover, auto table of contents, severity
badges, print-ready A4 PDF with classification strips on every page.

One file, zero dependencies, works from `file://` offline, prints to PDF
from any Chromium/Firefox without a single external asset.

## Why

AI-generated pentest reports were coming out as raw markdown — content
right, shape wrong. Handing a client 40 pages of monospace markdown is a
bad look, and hand-formatting it into a corporate template every time is
an afternoon nobody bills for. This template takes the *exact section
structure report-writer enforces* (Section 3 → 2 → 1 → appendixes) and
mechanizes the derivative parts that are easy to get wrong when a human
(or a model) merges content:

- The **Section 2 findings table is derived from Section 3** by the engine,
  so the table can never disagree with the findings — count, order,
  severity, links. The skill demands they match; here they match by
  construction.
- The **Overall Risk Rating bar chart is computed from the actual finding
  counts**, replacing the Mermaid chart the skill asks for with something
  that prints. No placeholder values possible.
- **CVSS v3.1 scores are recomputed from the vector** with the official
  formula (AV → C/I/A weights, scope-aware PR, the 3.1 rounding rule).
  A stated score that disagrees with its own vector gets an amber draft
  chip at the exact spot. The most common AI report failure — a vector
  that doesn't compute to its own score — is caught before the client is.
- **Tier omission rules, redaction and VERIFY tags** all render as real
  typographic elements, not bracket noise.

## Requirements

- A browser. That's it. No server, no build step, no fonts fetched, no
  CDNs. If you can open the file, you can ship the report.

## Usage — shipping a report

1. **Copy** `template.html` to `report-<client>.html`.
2. **Generate the content** with the
   [`report-writer`](../../skills/report-writer/) skill. Respect its
   build order — Section 3 first, then 2, then 1, appendixes last. The
   skill gates each section behind your review; the merge step below is
   not a substitute for that.
3. **Merge into the data block.** Replace everything between the
   `REPORT-DATA:START` / `REPORT-DATA:END` markers with a `REPORT`
   object. Hand your AI this prompt:

   > Merge the following penetration test report sections into a single
   > JavaScript object following the dossier schema (`const REPORT = {...}`,
   > fields documented in the `REPORT-DATA` block of the template and the
   > schema section below). Keep the build order data: each finding from
   > Section 3 as one object in `findings` (id, title, description, ids,
   > grc, severity, cvss {vector, score}, hosts, ticket, replicate steps,
   > remediation tiers), scope/methodology in `scope`, the Section 1
   > prose in `exec`, appendix material in `appendix.blocks`. Prose
   > fields are trusted HTML: inline `<code>` for commands, `<pre>` for
   > outputs. Keep `[REDACTED_SECRET]` and `[VERIFY]` tags as literal
   > text — the engine styles them.

4. **Screenshots.** Drop the image files next to the HTML and set `img`
   on the matching figure in `appendix.figures`. Empty figures render as
   dashed *screenshot slots* telling you what to drop where — they
   disappear once the image loads (a wrong path degrades back to the
   slot, never a broken image icon in front of a client).
5. **Clean, theme, print.** Fix every amber draft chip (they only exist
   on screen), pick a theme in the draft toolbar (or hard-code
   `data-theme` on the `<html>` tag — that's what ships), then print to
   PDF: A4, background graphics **on**, margins "Default". The toolbar
   hides itself in print.

### Company logo / corporate branding

Two logo slots on the cover — `brand.logo` (your shop) and `client.logo`
(the client), paths relative to the HTML file. Empty paths render labeled
placeholder frames so the space is always visibly reserved, along with
`brand.company`, `brand.tagline`, `brand.contact`, `client.name` and the
engagement metadata grid (ID, type, window, issued, version, authors,
classification). The classification string drives the cover band and the
per-page strips in print. A custom confidentiality paragraph can be set
via `brand.conf_note`; otherwise the engine writes a standard one naming
the client and your company.

## The REPORT object — schema

| Field | What it is |
|---|---|
| `brand` | consultancy identity: `company`, `tagline`, `logo`, `contact`, optional `conf_note` |
| `client` | `name`, `logo`, `classification` (drives cover band + print strips) |
| `meta` | `id`, `title`, `type`, `start`, `end`, `issued`, `version`, `authors[]` — the cover grid |
| `exec` | Section 1 prose: `overview`, `outcomes`, `scenario`, `implications`, `advice` (the risk chart between implications and advice is engine-drawn) |
| `scope` | Section 2: `in_scope[]`, `out_of_scope[]`, `accounts[]`, `methodology { intro, steps[], note }` — the findings table under it is engine-derived |
| `findings[]` | Section 3, one object per finding: `id`, `title`, `description`, `ids` (CVE/CWE/ATT&CK row), `grc`, `severity`, `cvss {vector, score}` or `null`, `hosts[]`, `ticket`, `replicate[]` (numbered steps, HTML), `remediation[{tier, team, steps}]` — omit tiers with no action, per the skill's rules |
| `appendix` | `intro`, `blocks[{title, body}]` (phishing results, OSINT, attack paths...), `figures[{id, caption, img}]` — the screenshot slots |

Conventions inside prose fields (trusted HTML):
- `<code>`, `<pre>`, `<blockquote>`, `<ul>/<ol>`, `<table class="tbl">`
  are all styled.
- `[REDACTED_SECRET]` renders as a black redaction bar — hover to peek,
  prints as a bar. Preserve usernames/hostnames; the skill's redaction
  rule applies.
- `[VERIFY]` / `[CVE-VERIFY]` / `[CWE-VERIFY]` render as amber chips, so
  honest uncertainty stays visible instead of becoming a hallucinated
  control number.
- CVSS vectors in the skill's literal format (`AV:N / AC:L / ... → 9.8`)
  are tolerated by the recompute — paste-friendly.

## Theming

All colors live in one clearly marked **THEME BLOCK** at the top of the
CSS. Swapping palettes is a one-attribute change:

```html
<html lang="en" data-theme="navy">
```

Four presets ship: `navy` (corporate default), `charcoal` (modern slate),
`oxblood` (burgundy / law-firm), `forest` (defense-green). The draft
toolbar (top right, screen only) hot-swaps them while you draft; the
`data-theme` value in the file is what ships.

**Your own corporate palette:** copy any preset block, rename the
`data-theme` value, adjust its eight variables (`paper`, `backdrop`,
`ink`, `ink-dim`, `line`, `soft`, `accent`, `accent-ink`), and add the
name to `THEMES` in the engine so the toolbar picks it up. Severity
colors are deliberately *not* themeable — Critical through Informational
must mean the same thing in every report a client ever sees.

## Printing

- A4, `@page` margins pre-set, every section starts a clean page, the
  cover fills one.
- Classification strip on top of **every** printed page, footer strip
  with company / engagement ID / issue date on every page.
- TOC page numbers and the findings table's *Page* column use CSS
  `target-counter` — real numbers in Chromium and Firefox, empty
  (graceful) elsewhere. Print from Chromium or Firefox for the full
  experience.
- `print-color-adjust: exact` is set globally — severity badges, the
  chart bars and the cover band survive PDF export with background
  graphics on.

## Operational notes

- The engine is generic and never needs touching: content merges only
  ever replace the `REPORT` object between the markers — same grammar as
  skool's `COURSE-DATA` block.
- The theme choice persists in `localStorage` while drafting; it does not
  affect what ships (that's `data-theme` in the file).
- The demo report inside the template is built from the report-writer
  skill's own worked examples (weak SSH creds, T1110.001, the 192.168.0.1
  scope samples) so the file documents itself. Replace it wholesale.
- Everything is client-side: the report never leaves the machine it's
  merged on. For a client deliverable that's the point.

## Legal

The template is just a template. The content you put in it is your
responsibility — authorized engagements only, and keep the redaction
rules from the report-writer skill when you merge.

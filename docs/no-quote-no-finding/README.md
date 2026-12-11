# No Quote, No Finding — pentest reports that survive sign-off

*It cost me one weekend of converting a decade of report reviews into homework!*

> **Everything your shells never told you about the paper.**
> 13 modules + a 23-item exportable runbook that takes a pentester who can
> pop boxes from "here is a zip of screenshots" to a sign-off-ready report:
> evidence discipline, finding anatomy, severity bands that stay consistent,
> CVSS v3.1 as hand-computed vector math, remediation engineers will actually
> do, an executive summary written last because outlines lie, and a QA pass
> that is a checklist, not a mood.

This is a report-writing course wearing an evidence-discipline straight
jacket. The audience is the person who owns the technical half of an
engagement — found the vulns, owns the scrollback — and then ships
disorganized reports; also anyone about to feed a report pipeline (human or
AI) and needing to know what the machine cannot catch. The course's thesis:
**no quote, no finding** — a claim with no quoted evidence does not exist —
and everything else (severity, CVSS, remediation, summaries, QA) is that one
rule wearing different hats. Which the course proves the long way: one
synthetic lab engagement's evidence folder is printed in the pages and every
exercise runs on it.

## Running it

One file, no build, no server. Open `no-quote-no-finding.html` straight from
`file://`, or drop it on any static host — it is designed to live on GitHub
Pages as a self-contained interactive course.

What the engine gives every reader for free:

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The runbook page exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Forced dark in this copy (see Theme) |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
GROUND TRUTH      why-reports-die · evidence-or-it-didnt-happen · finding-anatomy
SEVERITY & MATH   severity-bands · cvss-the-eight-dials · cvss-scope-and-the-rounding-trap · ids-and-controls
BUILD THE REPORT  build-order · replicate-and-remediate · scope-and-the-table · executive-summary
SHIP IT           qa-and-signoff · the runbook (23-item exportable, written last from the content)
```

Every module ends with an exercise in the classic French coding-school pool
style: a hard-looking subject with a concrete given/ship pair, constraints
implied by the evidence on the page, and the moment of "wait, that's it?"
once the concept clicks. The exercises are evidence-discipline drills by
design — triaging a junior's vibes, hunting quotes in a LOOT folder,
assembling findings, banding against one bar, recomputing CVSS vectors by
hand, catching seeded table mismatches, diffing an outline-derived summary
against a findings-derived one, and a QA pass over a deliberately broken
draft where the seeded-error count is the grade.

## The CVSS math is verified, not remembered

The two CVSS modules teach v3.1 as literal arithmetic. The specification
document (FIRST) was fetched at build time and the equations, Table 16
weights, qualitative rating scale (Table 14) and the Appendix A Roundup
pseudocode were ported to a script that recomputed every walkthrough score
printed in the course — the 9.8 for the running weak-SSH-creds vector
(`AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`), the 10.0 and 9.9 scope-changed
cases (including the PR weight flip 0.62→0.68), and the 6.3 and 1.8 exercise
answers. The rounding trap is verified against the spec's own examples
(Roundup(4.02) = 4.1, Roundup(4.00) = 4.0, and the floating-point 0.1+0.2
case). The exercise keys in the expandables are those script outputs.

## Theme

Forced stamp-red-on-dark: accent `#D64545` on the template's default dark
background (`#0d1117` family), slate `#93a6b3` as secondary — no light mode,
this is a report course. Two small tweaks were made to this copy's engine
(the shared template is untouched): the accents live in the copy's `:root`,
the light-mode block is replaced with the identical dark palette, and the
theme toggle button is hidden — a stale `light` value in a returning
visitor's `localStorage` falls through to the same red-on-dark look.

## The ecosystem hook

The course is the human-craft half of this repo's report pipeline:
[`skills/report-writer`](../../skills/report-writer/) is the agent prompt
that writes reports in this exact shape, and
[`vibe/dossier`](../../vibe/dossier/) is the single-file template that renders
them — deriving the findings table, recomputing every CVSS vector at render
time and flagging score mismatches. One info callout late in the course
points there; the content stays complementary — the skill and the template
are for machines, this course is for the person feeding them.

## Provenance & snapshot

Built December 2026. Research snapshot: **December 2026**. Version-sensitive
facts were fetched at build time, not remembered: the CVSS v3.1 specification
document from FIRST (the v3.1 spec is archived/stable — the math will not
move); MITRE ATT&CK verified live at **v20.1** (October 13, 2026 – current),
including the T1110.001 Password Guessing label used in the running example;
the weakness/vulnerability split and CWE usage discipline from MITRE's CWE
pages (About page updated September 2026, FAQ October 2026); the NIST
mappings (AC-2 Account Management, IA-5 Authenticator Management) verified
against the SP 800-53 Revision 5 control set. One deliberate absence: the
course does **not** assert an ISO 27001:2022 Annex A clause number — the
ids-and-controls module teaches verify-before-cite on that exact case,
because a hallucinated control number costs more credibility than an honest
[VERIFY] flag. Framework and catalog facts rot — if ATT&CK ships v21 or CWE
renumbers a weakness, re-verify module 7's rows before teaching them.

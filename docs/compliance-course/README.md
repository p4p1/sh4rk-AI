# Pentesting as Compliance Evidence — the OFFSEC → GRC translation course

*It cost me one entire context window — the session died finishing this
course, so it must have been an expensive one!*

> **From box to binder: what your report has to become for PCI, ISO, NIS2
> and DORA to accept it.**
> 13 modules + a 24-item exportable drill deck, in the format of CISO
> objections you answer aloud — covering four regimes (PCI DSS v4.x,
> ISO/IEC 27001:2022, NIS2, DORA) module pair by module pair: what each
> demands, then what evidence each one actually consumes — and progress
> tracking that survives browser restarts, all in one HTML file with zero
> dependencies.

A course for pentesters moving toward the consulting half of the job:
selling, scoping and writing engagements that land as compliance
evidence. The thesis — compliance frameworks don't consume exploits,
shells or CVSS scores, they consume **verifiable statements about
controls** — is taught the long way: the five-part evidence chain
(scope, methodology, independence, control mapping, disposition) is
applied to all four regimes, every module ends in a "CISO SAYS / YOU
SAY" objection drill, and the runbook is a claim-only flashcard deck of
24 client objections with no printed answers, because recall is the
exercise.

## Running it

One file, no build, no server. Open `compliance-course.html` straight
from `file://`, or drop it on any static host — it is designed to live
on GitHub Pages as a self-contained interactive course.

What the engine gives every reader for free:

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The drill deck exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Both modes, toggle in the corner (this course ships a proper light palette too) |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
ORIENTATION        from-box-to-binder · grc-lingo-for-testers
PCI DSS V4.0       pci-dss-requirements · pci-dss-evidence
ISO/IEC 27001      iso-27001-requirements · iso-27001-evidence
NIS2               nis2-requirements · nis2-evidence
DORA               dora-tlpt-requirements · dora-tlpt-evidence
SYNTHESIS & DRILLS cross-framework-mapping · tester-grc-friction ·
                   ciso-drill-deck (24-item exportable, written last
                   from the content)
```

Each framework gets a requirements module (what the regime demands, in
operator terms) followed by an evidence module (what artifact the
assessor, QSA, auditor or supervisor actually accepts, and the
engagement structure that produces it). The synthesis section lines
all four up in one table — testing driver, frequency, who tests,
evidence artifact, enforcement — then walks the four predictable
tester-vs-GRC disputes (CVSS translation, scope anchoring, the
"remediated" fight, severity framing) with a professional resolution
path for each.

## The legal framing, pinned

The version-sensitive legal claims the course commits to, as of the
build snapshot:

- **PCI DSS** — v4.0.1 (June 2024) is the current text; the future-dated
  v4.x requirements became effective 31 March 2025.
- **NIS2** — transposition deadline 17 October 2024; 19 member states
  received reasoned opinions on 7 May 2025; the January 2026
  simplification proposal is *proposed, not law*. Art 21(2)(f) (the
  effectiveness-testing duty) applies to all NIS2 entities from the
  directive itself.
- **IR (EU) 2024/2690** — binding only on the digital-infrastructure
  subgroup (cloud, data centres, DNS, CDN, managed security and
  similar); for everyone else — industrial and manufacturing entities
  included — it is persuasive interpretive guidance national
  authorities draw on, not a direct obligation. The course scopes it
  that way everywhere it appears.
- **DORA** — applies since 17 January 2025; TLPT runs on TIBER-EU and
  register-grade providers, which no standard pentest substitutes for.

## Provenance & snapshot

Built December 2026. Research snapshot: **December 2026** — and this is
the course whose content rots fastest, because half of it is live EU
regulatory state: NIS2 transposition moves monthly, the amendment
proposal is working through the process, and national supervision
practice is still forming. Re-verify the NIS2 modules before quoting
them in an engagement after mid-2027; the PCI dates and DORA's
application date are fixed history and will not move. The directive and
regulation texts were read from EUR-Lex at build time (CELEX
32022L2555, 32024R2690, and the DORA regulation), not remembered.

## Theme

Fiduciary blue `#4c8bd9` with a sage-green secondary `#7db59a` — the
consulting-deck palette, deliberately the calmest accent in the catalog.
Ships with a matched light palette (`#3a6da8` / `#4c8b68`); the theme
lives in the course data block and hot-swaps through the generic
engine, no copy-specific tweaks — the shared template is untouched.

## The ecosystem hook

This is the frameworks half of the report pipeline. The craft half is
[`docs/no-quote-no-finding`](../no-quote-no-finding/) (evidence
discipline, finding anatomy, CVSS math), and the machine half is
[`skills/report-writer`](../../skills/report-writer/) + 
[`vibe/dossier`](../../vibe/dossier/) — the agent prompt and template
that render reports in exactly this control-mapped shape. One
engagement, all four halves.

# report-writer

> **A senior pentester report-writer agent definition.**
> Hand it raw engagement notes, get back a C-level-ready report with
> defensible CVSS scores and GRC mappings.

## What it does

Turns findings, tool output and engagement notes into a four-section
report built in reverse (Section 3 → 2 → 1 → appendix), because the
executive summary is derivative of the technical truth — never the other
way around:

1. **Executive Summary** — C-Level language, zero unexplained jargon
2. **Test Scope and Method** — for whoever booked the audit
3. **Technical Explanation** — one block per finding: overview table,
   replication steps, tiered remediation
4. **Appendixes** — campaign results, attack paths, OSINT

## The rules that matter

- **Anti-hallucination**: no invented CVE/CWE numbers, no approximated GRC
  control clauses — `[VERIFY]` markers when uncertain, verified CVSS
  vectors metric by metric before any score is emitted
- **Redaction by default**: secrets become `[REDACTED_SECRET]`,
  operational context (hostnames, usernames, endpoints) survives
- **Review gates**: never drafts Section 1 before Section 3 is locked

## How it's loaded

opencode auto-triggers it on report-writing work via `skills.paths` in
the repo's [`opencode.json`](../../opencode.json). Portable: the whole
`SKILL.md` pastes straight into any other AI as a system prompt.
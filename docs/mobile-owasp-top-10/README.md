# OWASP Mobile Top 10 — Exploit It, Explain It, Report It

*It cost me a few dollars of vibecoding to have an AI build me a whole mobile pentest course!*

> **The OWASP Mobile Top 10, taught the way pentesters actually work.**
> 17 modules, 26-item master checklist, every Top 10 category with the
> vulnerable code, the exploit, the root cause, the fix — and a sample
> pentest-report finding you can expand. Progress tracking survives browser
> restarts, the checklist exports to markdown, all in one HTML file with zero
> dependencies.

A course for **developers** who want to understand mobile security from the
attacker's chair: what each OWASP Mobile Top 10 (2016, M1–M10) category
really is, how to exploit it in a lab, why the code ended up that way, how
to fix it — and how to read the pentest report that lands on your desk
afterwards. Each vulnerability module ends with a collapsible **sample
report finding** (severity, CVSS vector, repro, impact, remediation) so
the "how do I recognize this in a real report" skill is trained on every
single page, not just the reporting module.

The setup section is deliberately deep where beginners actually break:
two full modules on **SSL pinning** — concepts/detection first, then the
Frida/objection bypass workflow with a troubleshooting matrix (crashy
apps, native pins, Flutter BoringSSL). Plus a general **APK static
reversing** module (apktool/jadx/MobSF/apkleaks) that finds half the Top
10 before the app ever runs.

## Baseline

Covers the **2016 OWASP Mobile Top 10** (M1 Improper Platform Usage →
M10 Extraneous Functionality) — the canonical list everyone means by
"Mobile Top 10" — cross-referenced throughout to the current OWASP
**MASVS/MASTG** controls (each category links its OWASP page and its
MASTG knowledge/test/best-practice pages). Tool versions and practices
reflect research done in **December 2026**: AlwaysTrustUserCerts for
the Android 7–16 system-CA problem (conscrypt/APEX-aware), the
httptoolkit frida-interception-and-unpinning script set, objection's
`android sslpinning disable`, MASTG crackmes (UnCrackable L1–L4,
Disable-flutter-tls-verification) and InsecureBankv2 as practice
targets. Tooling moves fast; the categories don't — when the 2024
Mobile Top 10 mapping replaces the 2016 canon, that's a new course, not
an edit.

## Running it

One file, no build, no server. Open `mobile-owasp-top10.html` straight
from `file://` — text, progress, checklists and export all work
offline. Every external link (OWASP/MASTG docs, tool repos, YouTube
walkthroughs) needs the network, but nothing embeds from it: no CDN, no
fonts, no images — the file is fully standalone by design.

What the engine gives every reader for free:

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The master checklist page (and the recon page) export to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Toggle in the sidebar; IDE-blue palette either way |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
LAB SETUP         mobile-lab · burp-android-ca · ssl-pinning-part-1 ·
                  ssl-pinning-part-2
STATIC RECON      apk-static-reversing
THE TOP 10        m1-improper-platform-usage · m2-insecure-data-storage ·
                  m3-insecure-communication · m4-insecure-authentication ·
                  m5-insufficient-cryptography · m6-insecure-authorization ·
                  m7-client-code-quality · m8-code-tampering ·
                  m9-reverse-engineering · m10-extraneous-functionality
                  (each ends in an expandable sample report finding)
REPORTS           reading-pentest-reports
MASTER CHECKLIST  the whole course as a 26-item exportable runbook
```

## Theme

Hot-swapped via the course's `theme` block — developer-style colors,
zero CSS edits, the shared template is untouched:

- **accent**: `#007acc` — VS Code's brand blue (buttons, nav highlight,
  TOC numbers, progress bar), brightened to `#3c9ae8` on dark IDE
  backgrounds
- **accent2**: `#4ec9b0` — VS Code's IntelliSense teal (info callouts,
  blue tags, table heads)
- **light mode**: the official darker variants — `#005a9e` blue +
  `#0f7b68` teal — for contrast on light backgrounds

## Under the hood

Built with the [`skool`](../../vibe/skool/) single-file course template
and the [`course-ripper`](../../skills/course-ripper/) skill in entry
mode A (topic given): shaping questions → TOC approval gate → per-module
research loop (search + fetch, every cited URL verified — nothing cited
that wasn't seen in a search result or fetched) → modules written →
master checklist derived last from the finished content → schema audit.
The course data is a single `const COURSE = {...}` object between the
`COURSE-DATA:START` / `COURSE-DATA:END` markers — regenerating content
means regenerating that block, nothing else. The sample-report CVSS
vectors are labeled illustrative on purpose: they teach the format, not
the score.

## Legal

Everything in this course assumes lab machines, deliberately vulnerable
apps, or explicitly authorized engagements — same framing as the rest
of this repo. SSL pinning bypass, runtime hooking and traffic
interception against targets you don't own or aren't contracted to test
is unauthorized access. If a module in here sounds like a crime without
a signed scope document, that's because it is one.

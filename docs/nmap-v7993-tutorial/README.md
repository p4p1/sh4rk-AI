# nmap 7.993 from Zero — The Course

*It cost me one focused evening of vibecoding an AI course on the one tool every pentester runs first!*

> **nmap from zero, for the home lab.**
> 7 modules, a 29-item exportable runbook, every version-sensitive fact
> fetched live from nmap.org and NVD at build time, and progress tracking
> that survives browser restarts — all in one HTML file with zero
> dependencies.

A course for aspiring pentesters meeting nmap for the first time: the
legal line first (lab and authorized targets only), then the core
workflow end to end — host discovery that reduces an IP range to a live
host list, port scanning with the six states and the scan types that
read them, service/version detection that turns open ports into named
software, NSE scripts that turn named software into candidate findings,
and output formats that make recon reusable next week. The final module
is the runbook, derived last from the written content.

## Version pin

This course tracks **nmap 7.993**, released **2026-10-23** — the current
release on the [official changelog](https://nmap.org/changelog.html) and
[download page](https://nmap.org/download.html) as of the research
snapshot below. Distro packages lag; if your `nmap --version` prints
something older, the NSE and version-probe behavior described here may
differ. If nmap ships a meaningful new release, this course gets a
version-pinned sibling folder, not an edit.

## Research baseline

Everything version-sensitive was researched during the **December 9,
2026** build, not from memory:

| Fact | Value | Source (fetched) |
|---|---|---|
| Current nmap release | 7.993, 2026-10-23 | nmap.org changelog + download page |
| Default host discovery probes | `-PE -PS443 -PA80 -PP`, ARP on local ethernet | nmap.org/book/man-host-discovery.html |
| Port states | 6: open, closed, filtered, unfiltered, open\|filtered, closed\|filtered | nmap.org/book/man-port-scanning-basics.html |
| `-A` composition | OS detection + version detection + script scanning + traceroute | nmap.org/book/man-briefoptions.html |
| NSE categories | 13 (broadcast…vuln) | nmap.org/book/nse-usage.html |
| `-sC` | equivalent to `--script default` | nmap.org/book/man-briefoptions.html |
| Timing templates | T0–T5, T3 default, T4 recommended on broadband | nmap.org/book/performance-timing-templates.html |
| `smb-vuln-ms17-010` target CVE | CVE-2017-0144, 8.8 HIGH (CVSS:3.1, published 2017-03-17) | NVD REST API + nmap.org/nsedoc |

The one CVE cited in the course (CVE-2017-0144 / EternalBlue) was
verified against the NVD REST API at build time — never memory.

## Running it

One file, no build, no server. Open `nmap-tutorial.html` straight from
`file://`, or drop it on any static host.

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` |
| Checklist export | The final runbook page exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Toggle in the sidebar; radar-green accent in dark, forest-green in light |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
ORIENTATION       rules-of-engagement
HOST DISCOVERY    host-discovery
EXECUTION         port-scanning-basics · service-version-detection · nse-scripts
REFERENCE         output-and-persistence
MASTER CHECKLIST  the nmap runbook (exportable, written last from the content)
```

## Theme

Radar-green palette via the course's `theme` block — `#39d353` accent +
`#58a6ff` secondary in dark mode, `#1a7f37` / `#0969da` in light. All
colors live in the course data; the shared template is untouched.

## Under the hood

Built with the [`skool`](../../vibe/skool/) single-file course template
and the [`course-ripper`](../../skills/course-ripper/) skill in entry
mode A (topic given): table of contents first, per-module research loop
against nmap.org and NVD, master checklist derived last from the written
modules, schema audit before ship. The course data is a single
`const COURSE = {...}` object between the `COURSE-DATA:START` /
`COURSE-DATA:END` markers — regenerating content means regenerating that
block, nothing else.

## Legal

Port scanning networks you do not own or are not authorized to scan can
be a crime — nmap's own book opens with that warning, and so does module
zero. Everything in this course assumes home-lab machines or explicitly
authorized engagements, same framing as the rest of this repo.

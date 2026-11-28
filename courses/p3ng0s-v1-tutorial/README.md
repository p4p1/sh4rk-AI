# p3ng0s.iso V1 — The Course

*It cost me one evening of vibecoding an AI course about my own OS!*

> **The rice docs, reborn as an interactive tutorial.**
> 18 modules, 29-item master runbook, progress tracking that survives
> browser restarts, and a checklist you can export to markdown — all in
> one HTML file with zero dependencies.

This is the **V1 course**: it covers the p3ng0s.iso that is online
*right now*, not the project in general. It was built from the wiki at
[leosmith.wtf/rice](https://leosmith.wtf/rice/) as fetched in November
2026 (docs carrying the April 2026 state: US-keyboard only, no
timezone, V1.0 live-only — no bare-metal install). Commands, folder
layouts and screenshots are pinned to that version. When the OS ships
meaningful changes, this course needs a re-pass — hence the V1 in the
folder name: a V2 gets its own course, not an edit of this one.

The whole workflow is in scope: building the .iso, flashing, the LOOT
partition boot modes (hashcat, dropbox, certs, registry), the offensive
tooling (git-appocalypse, swiss_parse) and the daily operation layer
(os_killer, udev automation, the dwm/st/dmenu rice). The course is a
condensation of the wiki, not a replacement for it.

## Running it

One file, no build, no server. Either open `p3ng0s-tutorial.html`
straight from `file://`, or drop it on any static host — it is designed
to live at
`https://leosmith.wtf/...` somewhere as the interactive companion to the
wiki.

What the engine gives every reader for free:

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The final runbook page exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Toggle in the sidebar; palette follows the rice colors either way |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
ORIENTATION       what-is-p3ng0s · loot-partition
BUILDING          building-the-iso · custom-builds · flashing
BOOT MODES        hashcat-mode · dropbox-mode · certs-and-registry · loot-extras
TOOLING           git-appocalypse · swiss-parse
DAILY OPERATION   os-killer-windows · os-killer-linux · udev-automation ·
                  dwm-desktop · terminal-workflow · dmenu-menus
MASTER CHECKLIST  the p3ng0s runbook (exportable, written last from the content)
```

## Theme

Hot-swapped to the rice palette via the course's `theme` block — all
colors live in the course data, zero CSS edits. Two small extensions
were made to this copy's engine (the shared template is untouched):
first visit always starts dark, and the themable property list was
extended to cover backgrounds and text tones, not just accents:

- **dark (default)**: the wiki's own colors end to end — `#FF875F`
  (orange) + `#9315b7` (purple) accents on the site's `#2f2b2f` warm
  dark gray, with orange `#ff875f` terminal text and `#464146`-on-orange
  buttons. Dark first no matter the OS preference (an explicit toggle in
  the sidebar still wins and persists).
- **light**: `#a95539` (terracotta — the site's darker orange) +
  `#7a0f97` (the rice purple, offset one step darker for light
  backgrounds)

## Assets

All 35 screenshots are hotlinked from
`https://leosmith.wtf/rice/img/` — same paths as the wiki, so the course
stays a single file and the images update with the site. Consequence:
the page needs the site online for pictures (text and functionality are
unaffected, and `file://` still works fine).

## Under the hood

Built with the [`skool`](../../vibe/skool/) single-file course template
and the [`course-ripper`](../../skills/course-ripper/) skill in entry
mode C (adapt your own material): read the full wiki, table of contents
approval gate, per-module verification of every cited URL, master
checklist derived last from the written modules, then a schema audit
before assembly. The course data is a single `const COURSE = {...}`
object between the `COURSE-DATA:START` / `COURSE-DATA:END` markers —
regenerating content means regenerating that block, nothing else.

## Legal

Course content is a condensation of the author's own wiki. Everything in
it assumes lab machines or explicitly authorized engagements — same
framing as the rest of this repo. If a boot mode in here sounds like a
crime without a signed scope document, that's because it is one.

## Why the name

The wiki decided the course name — it's the wiki with checkboxes. The V1
is because the checkboxes point at one exact version of the OS: when
p3ng0s grows up, the wiki gets updated in place but this course gets a
V2 sibling instead. Homework optional. Cracking overnight mandatory.

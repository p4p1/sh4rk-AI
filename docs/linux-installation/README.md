# Linux — Installation & Configuration (le cours)

*It cost me one 2020 Linux course, a 2024 Canva PDF export and an evening of vibecoding to give my own course checkboxes!*

> **The author's own Linux course, ported from its PDF and refreshed — en français.**
> 17 modules, a 24-item exportable checklist, progress tracking that survives
> browser restarts, and the original course screenshots — one HTML file plus its
> image folder, zero dependencies.

This is the port of **my own French Linux course** — written in **2020** (the
"Linux Installation" Canva PDF is the October 2024 export of it): distributions,
window managers, package managers, the
Linux filesystem, installing on a VM (VirtualBox) or bare metal (Etcher + BIOS),
the starter package list, dotfiles, bash scripting and your first theming. The
course content is in **French** — the wrapper (this README, the site card) is in
English because a bit of diversity is fun.

The port is entry mode C of the [`course-ripper`](../../skills/course-ripper/)
skill: structure, exercises and screenshots come from the PDF; **facts were
re-verified at port time** (research snapshot: **December 17, 2026**): current
LTS/stable versions, tool versions and every link the original cited. What
changed since the PDF: Ubuntu 18.04 in the VM screenshots is now EOL (the
workflow is unchanged), neofetch is archived (fastfetch is the swap), Etcher
renamed itself back from balenaEtcher, and one linked gist died (dropped).
Screenshots stay 2020-vintage on purpose — they are the course's own material.

## Running it

Open `index.html` in a browser. That's it — works from `file://` and from any
static host (it lives on this repo's GitHub Pages). The 19 screenshots sit in
`images/` next to the file (relative paths), so keep the folder together.

| Feature | Behavior |
|---|---|
| Progress | "Marquer comme terminé" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The final page exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Toggle in the sidebar; Tux blue either way |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
COMPRENDRE LINUX   linux-bases · distributions · window-managers ·
                   package-managers · architecture
INSTALLATION       preparer-installation · installer-machine-physique ·
                   installer-machine-virtuelle · processus-installation ·
                   installer-paquets
CONFIGURATION      packages-utiles · fichiers-configuration · scripts-bash
CUSTOMISATION      plusieurs-window-managers · creer-son-theme
RÉFÉRENCES         exemples-et-ressources · checklist-maitre
```

## Theme

Hot-swapped via the course's `theme` block — deep Tux blue `#04458F` picked by
the author, sage-green secondary, light-mode variants one step brighter. All
colors live in the course data, zero CSS edits.

## Under the hood

Built with the [`skool`](../../vibe/skool/) template: the course data is a
single `const COURSE = {...}` object between the `COURSE-DATA:START` /
`COURSE-DATA:END` markers — regenerating content means regenerating that block,
nothing else. The build inputs (per-section `parts/`, the assembled
`course-data.js`, and `research-notes.md` logging every fetched/verified URL)
live in `private/linux-installation/` — the workshop stays private, only the
shipped course is public. Screenshots were extracted from the source PDF with
`pdfimages` + alpha-mask merge, OCR-triaged, and renamed to content slugs.

## Legal

The author wrote the source course; all screenshots are his. The security
tooling mentioned (nmap, Kali references) keeps the lab / authorized-engagement
framing of the rest of this repo.

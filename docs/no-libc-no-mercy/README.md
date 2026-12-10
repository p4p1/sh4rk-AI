# No Libc, No Mercy — build a PIC-compliant CRT from zero

*It cost me one evening of turning my own homework into someone else's favorite course!*

> **Everything `hello world` never told you.**
> 12 modules + a 26-item exportable runbook that takes an infosec-coded C
> beginner from "what even runs before main" to a position-independent,
> CRT-free, zero-relocation opcode blob loaded and executed at ASLR-randomized
> addresses — with every command in the course actually run and verified.

This is a C course wearing malware-developer clothes. The audience is the
person who did the beginner maldev modules — can splice a shellcode loader
together — but has never questioned what the C runtime does for them, and
freezes when someone says "no libc, no globals, position independent".
The course's thesis: the scary-sounding constraints (custom entry points,
freestanding code, PIC discipline) collapse into "don't use global variables
and pass state through parameters" once you've seen the disassembly that
proves it. Which the course does — real `objdump` and `readelf` output,
captured from the exact commands printed on the page.

## Running it

One file, no build, no server. Open `no-libc-no-mercy.html` straight from
`file://`, or drop it on any static host — it is designed to live on GitHub
Pages as a self-contained interactive course.

What the engine gives every reader for free:

| Feature | Behavior |
|---|---|
| Progress | "Mark complete" per page, % bar, green markers in the TOC |
| Session memory | Page position, completions and every checkbox persist in `localStorage` — close the tab, come back, resume |
| Checklist export | The runbook page exports to markdown / HTML / `.md` download, ticks baked in |
| Light / dark | Toggle in the sidebar; crimson accent in both modes |
| Deep links | Every module has a `#module-id` hash; arrow keys page through |

## Module map

```
BOOTSTRAP            what-the-crt-hides · style-as-a-weapon
STRING CORE          pointers-as-only-state · the-string-family · numbers-and-bases
MEMORY               the-heap-from-scratch · split-and-conquer
STRUCTURES & DISPATCH  structs-unions-bitops · function-pointer-tables · linked-lists-the-clist
GOING PIC            pic-without-tears · capstone-the-mini-crt
MASTER CHECKLIST     the runbook (exportable, written last from the content)
```

Every module ends with an exercise in the classic French coding-school pool
style: a hard-looking subject with a given prototype, constraints listed, and
the moment of "wait, that's it?" once the concept clicks. The coding style is
enforced from module 2 onward — no typedef, no goto, no globals, aligned
declarations, two nested loops max, and the 25-line rule as anti-spaghetti
training wheels (relax the number later, never the principles). The trivia
callout names the family: this is the norminette-adjacent discipline from 42
and Epitech.

## Theme

Forced amber-on-dark: accent `#FDDD00` on background `#1D1A00`, CRT-phosphor
style — no light mode, this is a dev course. Two small tweaks were made to
this copy's engine (the shared template is untouched): the palette lives in
the copy's `:root`, the light-mode block is replaced with the identical dark
palette, and the theme toggle button is hidden — a stale `light` value in a
returning visitor's `localStorage` falls through to the same amber look.

## Provenance & snapshot

Built December 2026 from the author's own first-year C pool hand written code
(structured as classic pool days: output, pointers, recursion, the string
family, allocation, structs, dispatch tables, lists) plus new
position-independence material. Research snapshot: **December 2026**.
Every command printed in the course was executed and verified on
**gcc 16.1.1, Linux x86-64** (the `-nostdlib` failure pair, the GOT
double-hop disassembly, the `R_X86_64_RELATIVE` smoking gun, the zero-reloc
blob pipeline, the mmap loader under ASLR). External links (the mycodeschool
pointers playlist, the 42 norminette repo, the vx-underground
MalwareSourceCode collection) were fetched live at build time. Toolchain
facts rot — if gcc 18 changes freestanding defaults, re-run module 1's
commands before trusting the page.

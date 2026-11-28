# skool

*It cost me 0.73$ to vibecode!*

> **One HTML file. Any course. Zero dependencies.**
> Paste an AI-generated course into the marked block, open the file, ship
> it. TOC, progress, session memory and checklist export come free.

Standardized from a one-off course page into a reusable single-file
course template: same sidebar table of contents, same final-page checklist
pattern, none of the content baked in. Built for the workflow where you ask
an AI for a course, it hands back a JavaScript object, you paste it in,
and it *just works*.

## The one-file contract

```
template.html
├── <style>                — all CSS (themeable via CSS variables)
├── COURSE-DATA:START      ┌ the ONLY block you ever edit
│   const COURSE = {...}   │ a demo course lives here, documenting the
├── COURSE-DATA:END        └ schema by being an instance of it
└── engine <script>        — nav, progress, storage, export. never edited
```

Everything below `COURSE-DATA:END` is a generic engine with **zero
course-specific logic**. The demo course it ships with is the schema
documentation: each page explains and demonstrates a piece of the format.

## Shipping a course

1. Copy `template.html` to `your-course.html`.
2. Replace everything between the `COURSE-DATA:START` / `COURSE-DATA:END`
   markers with the generated course. (AI prompt hint is on page 1 of the
   demo — hand it to your model of choice.)
3. Open the file. Done.

No build, no server, no network — works from `file://`, offline, forever.

**Need a course generated?** This template ships with a companion skill:
[`skills/course-ripper/SKILL.md`](../skills/course-ripper/SKILL.md) — hand it a topic, a
table of contents, or your own course material (slides, notes, a whole
instructor-led week) and it researches, drafts and audits a `COURSE` object
that pastes straight into the markers above.

## The course schema

```js
const COURSE = {
  id:     'course-slug',       // storage key + export filenames
  label:  'EYEBROW',          // small label above the sidebar title
  title:  'Course Title',
  theme:  {                    // optional — hot-swaps the palette
    accent:  '#c9a84c',        // primary:  buttons, nav, TOC numbers, progress
    accent2: '#7d9fb5',        // secondary: info callouts, tags, table heads
    dark:  { accent: '#hex', accent2: '#hex' },  // optional per-mode
    light: { accent: '#hex', accent2: '#hex' }   // optional overrides
  },
  modules: [
    {
      id:      'slug',         // unique, hash-friendly — used as #deep-link
      section: 'GROUP LABEL', // TOC group; consecutive same labels merge
      title:   'Page Title',
      sub:     'one-liner',   // optional
      eyebrow: 'MODULE 00 / X',// optional — auto-generated from index+section
      content: `HTML string`  // the page body (classes below)
    }
  ]
};
```

**Supported content classes** — `section-head`, `callout`
(`warn` / `info` / `tip`), `pre`, `code`, `table`, `ul`/`ol`, `tag`
(`red`/`amber`/`blue`/`green`), `expand-wrap` (collapsibles), and
`ul.checklist` — any page holding one gets the export toolbar
automatically.

**Module content is HTML inside a JS template literal**, so keep a literal
closing-script sequence out of it (write `&lt;/script&gt;` or split the
string if a page ever needs to show one).

## What the engine handles

| Feature | Behavior |
|---|---|
| Sidebar TOC | Auto-built, auto-numbered, grouped by consecutive `section` labels. No index bookkeeping. |
| Progress bar | "Mark complete" per page → % bar + green page markers. |
| Session memory | Current page, completed pages and **every checkbox** persist in `localStorage` under `skool:progress:<course-id>` — close the browser, resume where you left off. Checkbox state is keyed by a hash of the item text: reordering lists is safe; editing text resets that item (so stale state from old course versions never bleeds in). |
| Checklist export | Toolbar on any checklist page: **Copy Markdown** (`# Course — Page` + `## Group` headings + `- [x]`/`- [ ]` with live tick state — paste-ready for a master checklist), **Copy HTML** (clean `<ul class="checklist">` fragment with `checked` baked in), **Download .md** (`<course>-<module>-checklist.md`). If the clipboard is blocked, a manual-copy modal with the text pre-selected appears instead. |
| Light / dark | Sidebar toggle, persisted per browser, applies to every course. First visit follows system preference. Neutrals flip per mode; accents come from `COURSE.theme`. |
| Deep links | Every page has a `#module-id` hash; hash changes are handled live, not just on load. |
| Keyboard | ← / → page through the course. |
| Reset | Sidebar button wipes this course's progress (with confirm). |
| Failure mode | No/invalid `COURSE` → a styled error page explaining exactly what to paste, not a blank screen. |

## Scale

Nine pages or a thousand: only one page renders at a time, the TOC is built
once, and the DOM stays flat — load time is just file parse. Measured:
**1000 modules (~840 KB of HTML) cold-parses and renders in ~1.2 s** in a
headless Chromium on commodity hardware; a normal 9–30 page course is
instant. The only real cost is file size itself, so keep media linked, not
embedded.

## Verified

Playwright end-to-end against the real file: initial render, TOC grouping,
nav clicks, checkbox persistence across reload, completion +
progress counting, Markdown/HTML export content, `.md` download filename
and payload, live export stats, theme toggle + per-mode accent overrides,
light mode, arrow-key paging, reset, expandables, bad-hash fallback, the
no-course error screen, and the 1000-module load — all green, zero console
errors.

## Legal

Template tooling only — no course content ships in the file beyond the
self-documenting demo. Whatever you paste in is on you: same framing as
everything in this repo.

## Why the name

skool — because it's one file that whole courses get pasted into, and
because school never really ends when your job is offense. Homework
optional. Checkboxes mandatory.

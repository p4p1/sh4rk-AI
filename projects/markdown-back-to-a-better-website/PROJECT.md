# bloggen — Hugo blog generator (PROJECT.md)

**Read this file fully before continuing this project.** It is the context-reset
document: everything researched, decided and built so far lives here. The vault
blog posts in `project/Website/blog/` are the source of truth; this tool stages
and builds them into a static Hugo site without touching the vault or the
website repo.

**Status: THEME CHOSEN (custom) + IMAGE LINKS CANONICALIZED + FULL 86-POST
BUILD WORKING + PER-POST EXTERNAL LINKS PORTED TO FRONTMATTER AND RENDERED
(ext references card) + CATEGORY PAGES REMOVED (chips-only filtering) +
PIPELINE RESTRUCTURED (production code in `project/Website/prod/`, exported
by `_scripts/export-blog.py`) + RSS FEED ENABLED (site `index.xml` + orange
subscribe button on the index) + ALL OUTPUT LINKS RELATIVE (`<site>/blog/`
mount — not site root) + FAVICON ON EVERY PAGE (`shortcut icon` link in
baseof head, `favicon.png` bundled to output root). Durable pipeline rules + gotchas are
MERGED INTO `AGENTS.md` ("Website blog pipeline") — that section is the
keeper once this file is nuked.** The
full-feature port (old sidebar cards, featured section, deploy) happens in a
FRESH CONTEXT (see "Next context"). This file is
lint-skipped (lint.py ignores `PROJECT.md` and `bloggen/`) and holds no `.md`
content files, so the vault lint is unaffected.

## Locked decisions (do not re-litigate)

- **Theme verdict: `custom`** (user decision). Stock themes were evaluated and
  REMOVED — user disliked them and they rendered metadata incorrectly vs
  custom. Clones of hugo-PaperMod / hugo-theme-stack / hugo-theme-terminal are
  gone; per-theme conf fragments and the PaperMod palette override were
  deleted. If ever re-cloning for comparison: PaperMod = pure CSS (builds),
  Terminal = ships precompiled CSS (builds), Stack = SCSS, needs
  `sudo pacman -S dart-sass` on this non-extended Hugo binary.
- Hugo v0.171.1, standard `+withdeploy` binary (NOT extended — no embedded Sass)
- Output filenames = source basenames verbatim: `<slug>.html` (e.g.
  `ntdll_reconstruction.html`, `random_xss_tools.html`) — backlinks must not break
- **Image refs in source posts are now canonical**: every local image ref in
  `blog/*.md` is `img/<dir>/<file>` (relative from the post — correct in BOTH
  Obsidian and the built site; posts and img/ share the same relative geometry
  in both worlds). Bulk-fixed by `fix_images.py` (833 refs, 85 files) — see
  "Image link history" below.
- Old per-post sidebar cards from the JSON (below) WILL be ported alongside new
  universal promo cards (Redbubble / GH Sponsors)
- **Per-post external links live in source post frontmatter** (user decision):
  `external_links:` — YAML block array of `{label, url}` maps, inserted after
  `description:`, always double-quoted (labels like `${IFS}` and
  `[YT] lock picking lawyer` break as plain scalars). Ported one-off (scratch
  script outside the vault) from the old sidebar JSON: http(s) links from
  per-post cards ONLY — promo cards excluded, deduped by URL, card order
  kept. 64 posts, 167 entries (max 8/post, avg 2.6); 16 promo-only + 6
  no-card posts got no key (correct — nothing to say). The stager passes
  source frontmatter through verbatim, so Hugo sees
  `.Params.external_links` with zero staging changes. All 64 validated
  YAML-round-trip against the JSON after port.
- **PIPELINE RESTRUCTURE (user request, this session):** production site code
  now lives in `project/Website/prod/` (hugo.toml + `themes/custom/`) —
  "this is the production code for the blog, generated FROM `blog/`". The
  old `bloggen/site/` staging dir and `bloggen/build.py` are DELETED
  (build.py multi-theme flags `--theme/--all/--list-themes`, 4-post sample
  and `deploy_path` rsync went with it — deploy is a fresh-context TODO).
  Exporter: `_scripts/export-blog.py`, run from the REPO ROOT (relative
  paths by design, NOT derived from its own location — guards + exits with
  a message if not at root), emits to a folder given as arg (default
  `project/Website/bloggen/dist/custom`). Legacy `layouts/_default/` was
  dropped: theme now uses new-style `layouts/{baseof,home,page}.html`
  (Hugo ≥0.146; `page.html` = old `_default/single.html`, `home.html` = old
  `index.html`) — verified byte-identical output via full-tree diff.
  `disableKinds` gained `"section"` (the unused /posts/ list page; the
  warning it caused was always there, old build.py just hid stdout on
  success — exporter prints hugo output always).
- **Ext references card DONE in this context** (user request): single.html
  renders a per-post card (`<h3>external references</h3>`) from
  `.Params.external_links` BELOW the socks card in the left cards column —
  `{{ with }}` guard means the 22 link-less posts render no card (verified:
  64 cards / 86 posts, zero empty). `.ext-links` styles in main.css match the
  toc link look (muted, hover→fg). Label/url render via `{{ .label }}` /
  `{{ .url }}` dot access on lowercase YAML map keys.
- Root index: list latest→oldest by frontmatter date, category chips filter
  client-side (JS), promo cards for "worth a read" posts
- Palette: bg `#2f2b2f`, text `#fff`, accent `#9315b7`
- Fully static output, deployable by copying to `ROOT_WEBSITE_REPO/blog/`
- Test exports go to `bloggen/dist/custom/` (php -S testable) — website repo
  is NOT touched (deploy is a fresh-context TODO, rsync from the OUT folder)
- Config in `project/Website/prod/hugo.toml` `[params]`: `redbubble_url` +
  `sponsor_url` are SET (user provided real links; merged into ONE
  "support the blog" card), `featured` filled with 2 test slugs (below),
  `deploy_path` present but UNUSED by the exporter (kept for the deploy
  step to read, or delete then).

## Layout

```
project/Website/
├── blog/                     SOURCE OF TRUTH: 86 posts + img/ tree + docs/
├── prod/                     PRODUCTION CODE (generates FROM blog/)
│   ├── hugo.toml             config: uglyURLs, disableKinds, [params]
│   ├── .gitignore            .hugo_build.lock (hugo writes it next to config)
│   └── themes/custom/        pure-CSS theme: assets/{css,js} +
│                             layouts/{baseof,home,page}.html + theme.toml
└── bloggen/
    ├── PROJECT.md            this file
    ├── .gitignore            dist/
    └── dist/custom/          DEFAULT export OUT (php -S testable)

_scripts/export-blog.py       exporter — run from repo root, OUT folder as arg
_scripts/fix_images.py        bulk normalizer for image refs (idempotent,
                              lives with the main vault scripts per user request)
```

Staging area (generated md, copied images, data) lives OUTSIDE the vault at
`~/.cache/p4p1-bloggen/{content,static,data}`. Images copy incrementally
(mtime compare). Full export of 86 posts + 790 assets ≈ 0.3s.

## How to build / test

```
python3 _scripts/export-blog.py --check        # full export + broken-ref scan (from repo root)
python3 _scripts/export-blog.py my/folder      # emit somewhere else
python3 _scripts/fix_images.py --dry-run        # re-check image refs (run after Obsidian mishaps)
php -S 127.0.0.1:8000 -t project/Website/bloggen/dist/custom
```

## Image link history (why fix_images.py exists)

The vault posts originally had 4 ref styles: vault-relative
(`project/Website/blog/img/...`, 105 refs — broken in Obsidian, broken in the
first scaffold build due to a build.py resolve() bug), bare basenames (~728 —
Obsidian-resolvable, ambiguous globally), `img/...` (correct), raw
`<img src="img/...">` (correct, 6 refs). First build.py dropped the
vault-relative rewrite → "most images broken" in user testing.
Resolution: (1) `fix_images.py` rewrote ALL resolvable local refs in the SOURCE
posts to `img/<dir>/<file>` (833 refs, 85 files, idempotent, fence-aware,
frontmatter untouched; AMBIG disambiguates `favicon.png` for `create-arch-iso`
→ `img/archiso/`); (2) build.py `resolve()` fixed to handle every local ref
class as a fallback safety net. `--check` now scans built output and fails on
any broken in-blog ref. Known non-issues: 2 `/rice/img/*` refs in
`p3ng0s-release.md` (old-site root, files not in vault, left as-is), 5 external
https image refs, 1 already-canonical `img/certs_infosec/THM-*.png`.

**Obsidian settings so it never happens again** (told to user): Settings →
Files and links → New link format = "Relative path to file" (the default
"Shortest path when possible" is what produced the bare/odd paths), and
"Use [[Wikilinks]]" = off. Obsidian never rewrites existing relative markdown
links on its own; "Automatically update internal links" only rewrites links
when a linked FILE is renamed/moved. If Obsidian ever mangles links again:
re-run `_scripts/fix_images.py`.

## custom theme notes

- Hero (user-specified, UPDATED twice): h1 now carries `{{ .Site.Title }}`
  ("p4p1 // blog") — the TOP BAR HEADER IS DELETED ENTIRELY (user live-tested
  both variants in inspect element; h1-in-hero won). Row with purple "<3" +
  a "main site" button (href="..", RELATIVE — parent of the /blog/ mount =
  main site root; user hand-edited this), then the crow logo from
  `project/Website/branding/logos_high_res/p4p1.png` (export-blog.py copies it to
  output root as `p4p1.png`; hard-fails if missing). Dead CSS gone:
  `.site-head`, `.brand`, `.site-nav`; `.hero h1` rules restored (main 2.1rem
  + mobile 1.5rem) — `<main>` starts the page now, posts keep the `<-` arrow.
- Category chips: hardcoded order in index.html — p3ng0s, malware, research,
  tutorials, projects, softwaredev, havoc, writeup (user-specified; havoc +
  writeup last). Categories not in the list auto-append after it (by count).
  Term page titles are humanized ("Malware") but post data-cats are raw
  frontmatter ("malware") — chips compare with `lower` (bug found in user
  testing: clicking a chip filtered to 0 posts). Keep both sides lowercase
  if the index template changes.
- Featured "worth a read" section on the index: renders `[params] featured`
  slugs as promo cards between hero and chips. Lookup verified on 0.171:
  `$.Site.GetPage (printf "/posts/%s" .)` resolves staged posts by slug.
  Currently 2 test slugs: `p3ng0s-devlog-archconf` (user calls it "devlog 1"),
  `ntdll_reconstruction`. Featured posts also stay in the master list —
  the card is a highlight, not an exclusion.
- Table of contents on posts: lives in the LEFT card column (user request),
  first card above the merch/sponsor cards, topped by the crow logo
  (`p4p1.png` at output root, 56px centered — ASCII penguin was tried and
  rejected by the user) + "table of contents" label. Config `[markup.tableOfContents]
  startLevel=2 endLevel=4` (posts use h2 + h4 headings, almost no h3 — CTF
  writeups use h4 for tasks). Guard is `{{ if .Fragments.Identifiers }}`
  NOT `{{ with .TableOfContents }}` — Hugo returns a non-empty empty-nav
  string for heading-less posts (5 of them), which renders an empty box.
  Sticky sidebar: long ToCs cap at `calc(100vh - 17rem)` and scroll
  internally so the promo cards stay reachable; mobile the toc card goes
  full width above the promo cards with a 50vh cap.
- Sidebar promo: ONE merged "Buy my socks here" card (user-specified copy —
  title is the socks joke, on-brand with the merch pattern; text: "Mascot
  stickers & merch, or fund the projects.") — solid RED "→ Redbubble store"
  button (`--red`) + outlined PINK "→ GitHub Sponsors" ghost button
  (`--pink`, fills on hover), URLs from `[params]`. Purple accent stays
  everywhere else; the hero button keeps `.btn` purple.
  The old per-post sidebar cards (JSON) still need porting — they will stack
  under this one.
- Post header: `.btn back-btn` arrow (`<-`, same pill as the hero one) FIRST
  in `.meta` before the date, `href=".."` (user-specified). RELATIVE BY
  DESIGN: deploy = `<site>/blog/*.html`, so `..` resolves ABOVE /blog/ →
  main site home (same target as the hero arrow). On the php -S test
  server (docroot = OUT) it 404s — expected, nothing above OUT locally.
  `.meta` has `align-items: center` (user live-debugged: the pill is taller
  than a text line and default flex stretch top-parks the text so it reads
  as floating up) — don't remove it.
- **CATEGORY PAGES REMOVED (user decision — chips filter client-side, no
  dedicated pages wanted):** `disableKinds = ["taxonomy", "term"]` in
  hugo.toml, `categories` nav link dropped from baseof header (nav element
  gone), post-list `.post-cat` chips are `<span>`s now (no term-page hrefs),
  `layouts/_default/taxonomy.html` + `term.html` deleted. GOTCHA: on Hugo
  0.171 `disableKinds` ALSO empties `.Site.Taxonomies` — the hardcoded chip
  order block silently rendered 1 chip ("all") in the first rebuilt test.
  Chips now derive categories from `.Site.RegularPages` params (`uniq`),
  hardcoded order first, stragglers appended — no Taxonomies dependency.
  Verified: 9 chips (all + 8), 0 `categories/` in dist, `--check` green.
- **RSS FEED (user request, this session):** `disableKinds` no longer lists
  "RSS". Site-wide feed template `layouts/rss.xml` (hand-rolled: channel =
  `.Site.Title` + home permalink, items = `.Site.RegularPages.ByDate.Reverse`,
  `<description>` = post `Description` frontmatter html-escaped, fallback
  plainified Summary; pubDate/guid RFC-ish "Mon, 02 Jan 2006 15:04:05 -0700").
  RELATIVE: channel link `{{ trim .Permalink "/" }}` → `index.html`, item
  link+guid `{{ trim .RelPermalink "/" }}` → `<slug>.html` (resolve against
  the feed URL — correct at `<site>/blog/index.xml`).
  Output: `index.xml` at OUT root (86 items, verified XML-parse). Index home
  gets a centered ORANGE `subscribe via RSS` button (`.rss-row` + `.btn-orange`
  bg `#f97316`, hover `#fb8c33`) right after the "worth a read" section —
  link + button both via `{{ with .OutputFormats.Get "rss" }}` (guards: posts
  render nothing). baseof head gets the `<link rel="alternate"
  type="application/rss+xml">` auto-discovery on home only. Old TODO idea
  "optional later: RSS" — done.
- **ALL OUTPUT LINKS RELATIVE — deploy = `<site>/blog/`, NOT site root**
  (user decision, this session): every generated page sits at output-root
  depth, so templates `trim` the leading `/` off RelPermalinks (css/js refs,
  home→post links, feat cards, rss button + auto-discovery). **GOTCHA: Hugo's
  DEFAULT link render hook rewrites any markdown link that matches a page
  to its ABSOLUTE RelPermalink** — that permalinkized every cross-link and
  is what user reported as "incorrect links after generation". Fix: theme
  ships verbatim `layouts/_markup/render-link.html` (`.Destination` rendered
  as written — no permalink treatment). `relativeURLs = true` was tried and
  REJECTED: it relativizes CONTENT refs too (`/rice/legacy` → `./rice/legacy`
  — resolves INSIDE /blog/, wrong; `--check` flagged 17). Body-link classes
  (exporter-side, staging only — sources untouched):
  `/blog/<slug>.html` + `/<slug>.html` (anchor `#frag` preserved) → relative
  `<slug>.html`; `/rice/*`, `/projects/*`, dead `/blog/post-1.html` stay
  absolute (correct at real site root, checker skips). Back arrows `..` =
  main site (parent of /blog/). Verified: symlinked OUT as `blog/` under a
  php docroot → 192/192 in-mount refs resolve, 86/86 feed links resolve,
  0 bad.
- Footer is a user-specified joke: "static, no 3rd party cookies (that's
  the main thing there isn't any of) :P" — the earlier "no JS" claim was a lie.
- Lightbox: click article image → fullscreen overlay, Escape/click closes,
  native pinch-zoom on mobile. Filter chips: client-side, no framework.
- **Mobile overflow FIXED (live-debugged with user)**: symptom — cards +
  article blew past the right edge on phones. Root cause: the 900px media
  query used `grid-template-columns: 1fr` and plain `1fr` = `minmax(auto,
  1fr)`, so the article track couldn't shrink below its min-content (nowrap
  code lines / long URLs / wide imgs set it; grid items default
  `min-width: auto`). Fix in main.css: mobile `.layout` → `minmax(0, 1fr)`,
  `.post { min-width: 0; overflow-wrap: break-word }`,
  mobile `.post table` → `display: block; overflow-x: auto` (1 table post),
  `.cards .card { min-width: 0 }` (same flex trap). Verified headless via
  probe over php -S (NOT file:// — root-absolute `/css/main.css` doesn't
  resolve there and the probe silently runs CSS-less): scrollW == vw on
  content-heavy posts, code blocks scroll inside `.highlight` as designed.

## Cross-link notes (judgment calls, user reviewed)

- `burp-suite-to-notion.md:17` — fixed source typo `projects/...` →
  `../projects/...` (line 55 of the same post confirms the target is the
  site-root `/projects/burp-http-to-notion/`).
- `wallpaper-gen.md:57` → `../projects/wallpaper-gen.html` and
  `websocket-mitm.md:35` → `../project/websocket_mitm.html` (singular
  "project" — possible typo, user should eyeball) point OUTSIDE /blog at the
  live site's projects pages. `--check` deliberately skips refs that resolve
  outside the blog root — off-blog links are the user's site's business.

## export-blog.py mechanics (verified working)

- Runs from the REPO ROOT (relative paths; guards with a clear exit if not)
- Per post: injects `categories: ["<category>"]` + `url: /<slug>.html` into
  front matter (`url` override forces root-level verbatim filenames), rewrites
  any non-canonical refs (safety net — same `resolve()` logic as before,
  incl. the AMBIG favicon disambiguation), stages to cache
  `content/posts/<slug>.md`; source posts are NEVER touched
- Copies referenced images (`img/` tree) + bare-named docs (2 PDFs → output
  root) into the cache static dir, incrementally (mtime compare); copies the
  crow logo to output root as `p4p1.png` (hard-fails if missing)
- Hugo invoked: `hugo --config hugo.toml -d <abs OUT> --cleanDestinationDir`
  (theme from config, no `-t`) with cwd `project/Website/prod` and env vars
  `HUGO_CONTENTDIR / HUGO_STATICDIR / HUGO_DATADIR` pointing into the cache
  dir (all verified on v0.171.1); prints hugo output ALWAYS (old build.py
  only printed on failure — hid warnings)
- `--check`: walks OUT, resolves every relative src/href, fails on
  broken in-blog refs (skips http, /absolute, and refs escaping OUT)
- NO deploy logic — deploy is a fresh-context TODO (rsync from OUT)

## Hugo gotchas discovered (save yourself the debugging)

- `.Site.Data` REMOVED in Hugo ≥0.156 — templates must use `hugo.Data`
- `uglyURLs = true` gives `<slug>.html` but the taxonomy LIST page renders as
  `categories/index.html` (term pages are `categories/<term>.html`) — MOOT
  since category pages are disabled; kept for if they ever come back
- `--cleanDestinationDir` only removes Hugo-tracked files; the exporter's image
  cache is mtime-based — if resolution logic changes, wipe
  `~/.cache/p4p1-bloggen/static` to avoid stale copies
- config `languageCode` deprecated (v0.158+) — harmless warning
- `--source`-relative `-d` is a trap: always pass absolute destination
- front matter `url: /<slug>.html` wins over section placement — this is what
  makes verbatim filenames work regardless of theme conventions
- SCSS themes (Stack etc.) need dart-sass or hugo-extended on this binary

## Source inventory (research results — do not redo)

86 posts in `project/Website/blog/`, uniform frontmatter:
`title, author, date, category, description`. Dates 2020-04-16 → 2026-12-04.
Two duplicate dates (2020-05-02, 2024-01-17) — Hugo tie-breaks acceptably,
verify order in full port. Categories: writeup(20) projects(16) tutorials(15)
research(11) softwaredev(8) havoc(7) p3ng0s(5) malware(4).

Images: ~841 refs over 86 posts; 790 asset files copied to output (img tree +
2 docs PDFs); 96 unreferenced img files skipped. `img/` is 270MB in the vault,
153MB in dist. One table (wreath-report.md). All fences tagged lowercase. No
Obsidian wikilinks in posts. External https images (5) + `/rice` refs (2)
are the only refs not bundled.

Old site cards data: `project/Website/tmp_will_be_marked_for_deletion_latersidebar.json`
(80/86 posts have cards; schema `{"cards": [{"title", "links":[{label,url}],
"image", "text", "html"}]}`). Card types: Links(53), p3ng0s(42),
thm-badge-workflow(15), My tryhackme account(13), Useful links(8), Book a
phishing campaign(7), Navigation(7), XSS_BOMB(6), Similar content(6),
Other posts(4), + a few one-offs. Cross-links inside cards are relative
`.html` — they keep working verbatim. `html` field holds raw embeds (e.g.
tryhackme badge `<script>`). Posts WITHOUT cards: breaking-in-os,
building-testing-machine, certs-infosec, linkedin-osint, tropdrole-writeup,
understanding-illegal-streaming. **Port status: the http(s) links from
per-post cards are DONE — they live in post frontmatter now (see Locked
decisions). What REMAINS JSON-only: promo cards (p3ng0s, XSS_BOMB,
thm-badge-workflow, phishing, tryhackme badge `html`), internal cross-links
(Navigation / Similar content / Other posts cards, relative `.html`),
site-absolute links (`/rice/`, `/blog/...`, docs PDFs), `#anchors`, and the
image/text fields. The full-port context decides their fate before the JSON
is deleted.**

## Next context — TODO (the full port)

1. Port cards: per-post "external references" card from frontmatter
   `.Params.external_links` is DONE (see Locked decisions + theme notes).
   The sidebar JSON still holds everything frontmatter does NOT: promo
   cards, internal cross-links (relative `.html`), site-absolute links
   (`/rice/`, `/blog/...`), `#anchors`, `image`/`text`/`html` fields.
   Decide here which of those still deserve rendering (export-blog.py can
   stage `data/cards.json` from the JSON for whatever survives), then delete the
   JSON. 6 posts without cards just show the universal card.
2. Deploy step: user sets the target (site repo path); `--check` + rsync the
   OUT folder → `<site repo>/blog/` with `--delete`; smoke test against the
   real repo. (export-blog.py has NO deploy logic — add it there or do it
   manually.)
3. Delete the old sidebar JSON once cards are verified in output.
4. Re-run `python3 _scripts/lint.py` — must stay green (source posts were
   modified by fix_images.py — link-only rewrites, fences untouched).
5. Optional later: image optimization (153MB dist), sitemap, 404 page.

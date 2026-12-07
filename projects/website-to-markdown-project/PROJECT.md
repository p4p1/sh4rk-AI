# Blog Obsidian Migration Project

## Objective

Port all blog content from `blog/*.html` to Obsidian-flavored markdown so that
future blog posts are written in Obsidian instead of hardcoded HTML. The HTML
files are generated from markdown going forward; hand-editing duplicated HTML
templates stops.

## Hard constraints

- **Filenames never change.** `post-name.html` becomes `post-name.md` with the
  exact same basename. This keeps every existing link intact (site pages, RSS
  `rss/blog.xml`, `sitemap.xml`, external backlinks). Converting markdown back
  to HTML must produce `post-name.html` at the same location it exists today.
- **Asset structure is preserved.** `blog-md/img/<postname>/` mirrors
  `blog/img/<postname>/`. Images, videos and any other extra content keep the
  `img/<postname>/` relative paths so they resolve identically in Obsidian and
  in the generated HTML.

## Current state

- `blog/` contains **86 posts** plus `index.html` and `post-1.html`.
- `post-1.html` is a leftover template with `TITLE` / `TIMESTAMP` placeholders
  and lorem ipsum. It is **excluded** from conversion.
- Every post is a full standalone HTML page: head (Bootstrap + theme CSS),
  post content column, sidebar widgets column, footer, and the code-prettify
  script tag. All of this chrome is duplicated in each file.
- 74 posts embed code with google code-prettify (`class="prettyprint"`), with
  no language metadata.
- 14 posts embed `<video>` tags pointing at `img/<postname>/...mp4` (plus a
  fallback download link).
- `rss/blog.xml` is maintained manually (has a `<!-- INSERT NEW POST HERE -->`
  marker).
- Per-post sidebar content: "Categories" card (in-page anchors), custom link
  cards ("Links", "Useful links", "p3ng0s", "The Team", etc.), "Similar
  content" card, plus two boilerplate cards ("Questions / Feedback",
  "Stickers & Donations") identical across all posts.

### Known issues in the source

1. **Dates are inconsistent and often malformed.**
   Examples: `Created on Fri. 16 Apr`, `Created on: Tue 01 Nov 2022 10:32:34 PM GMT`,
   typos (`Wen.`, lowercase `tue.`), month names unabbreviated vs abbreviated,
   and the literal `TIMESTAMP` placeholder in the template.
2. **Image dir names don't match post filenames.**
   e.g. `dwm-fibonacci-patch.html` uses `img/dwm_fib_post/`, some dirs are
   capitalized (`Anonymous/`, `Ice/`, `GamingServer/`) while post files are
   lowercase-dashed. A full mapping is needed for the audit step.
3. **Code blocks carry no language** — prettify infers at runtime. Any MD
  conversion needs a language guess per block (fenced code with language tag
   for syntax highlighting in Obsidian).
4. **Broken / unusual HTML**: heading hierarchy jumps (h1 -> h3 -> h5),
   invalid `<p><ol>` nesting (wreath-report), inline-styled tables, stray
   `<p></p>`, typos in content (kept as-is, not fixed by the migration).
5. **Mixed asset paths**: relative `img/DIR/...`, absolute `/assets/...`, and
   external hotlinks (github raw, tryhackme s3) all coexist.

## Target structure

```
blog-md/                      # open THIS folder as the Obsidian vault root
├── post-name.md              # one per source post, identical basename
├── img/
│   └── <postname>/           # mirrored from blog/img/, same subdir names
│       ├── *.png|gif|jpeg
│       ├── banner.png        # external banners ripped local (localize_images.py)
│       └── *.mp4             # videos stay with the post assets
├── assets/                   # referenced site-rooted /assets/ files
└── docs/                     # referenced site-rooted /blog/docs/ files (PDFs)

sidebar.json                  # repo root: per-post sidebar card data
```

**Vault setup**: open `blog-md/` itself as the vault root in Obsidian —
relative asset paths (`img/...`, `assets/...`) resolve from there.

### Frontmatter schema (per post)

```yaml
---
title: Post title                 # from <h1 class="mt-4">
date: 2026-12-04                 # normalized ISO 8601
author: p4p1
category: malware                # see category list below
description: >                   # from rss/blog.xml <description>
  Short summary of the post
---
```

- Dates are normalized to ISO 8601 in `date`; the original `Created on ...`
  text is dropped. Malformed dates (typos, `TIMESTAMP`) are flagged for
  manual date reconstruction (git history / RSS pubDate as sources).

### Categories

Fixed list:

| category     | covers                                                |
|--------------|-------------------------------------------------------|
| writeup      | THM/CTF/lab writeups, offsec course reviews           |
| p3ng0s       | p3ng0s posts and devlogs                              |
| malware      | malware dev, evasion, loaders, offensive C internals   |
| projects     | project devlogs and releases (xss-bomb, pwa-phishing) |
| research     | general security research / fallback                  |
| havoc        | havoc C2 posts                                        |
| tutorials    | setup guides and how-tos                              |
| softwaredev  | dev tooling, scripts, packaging, code-focused posts   |

- Assignment: keyword inference over filename + title first
  (`_tools/mdconvert.py:CATEGORY_RULES`); posts with no keyword match
  default to `research` and are flagged for manual assignment.
- Manual fixes/overrides live in `_tools/categories.json`
  (`{"post-name": "category"}`) — explicit override always wins.

### Body conversion rules

- **Banner image**: every post has a preview/banner image in the template
  header. It is kept as the **first line of the markdown body** so all posts
  still open with their banner. External banner URLs are then ripped local
  into `img/<postname>/banner.<ext>` by `_tools/localize_images.py` (dead
  originals are left external and documented).
- Body contains only post content: everything from after the preview image
  `<hr>` to before the sidebar column. Template chrome (head/footer/scripts)
  is dropped.
- Code blocks become fenced with a detected language: ``` ```python ```.
- `<video>` tags become markdown links to the same asset path
  (`[video](img/DIR/file.mp4)`); Obsidian renders a playable link, and the
  HTML pipeline can regenerate the `<video>` element.
- `<iframe>` embeds become link placeholders (`mdconvert.py:embed_md`):
  youtube/nocookie → `[video](watch url)` (`start=3` → `&t=3s`), everything
  else (scribehow, canva) → `[embed](src)`. Styled back into embeds by hand
  later.
- gist `<script>` embeds become plain `[gist](gist page url)` links (`.js`
  stripped).
- Anchor-wrapped images (`<a><img></a>`) become linked-image markdown
  `[![alt](src)](href)`.
- In-page anchors (`#section-id`) survive because heading ids are generated
  from the same heading text.

### Internal link handling

- Post-to-post links keep their **`.html` hrefs verbatim**
  (e.g. `[NTDLL-Reconstruction](ntdll_reconstruction.html)`). This is
  round-trip safe: the HTML generator emits identical links with zero
  rewriting. Trade-off: these links do not navigate inside Obsidian —
  accepted. Site-absolute `/blog/<post>.html` variants are also kept
  verbatim.
- Asset links in site-absolute form (`/blog/docs/...`, `/blog/img/...`,
  `/blog/assets/...`) are normalized to vault-relative paths
  (`mdconvert.py:normalize_href`) so PDFs/images open in Obsidian; they
  resolve identically when served from `/blog/`.
- Links to other site areas (`/rice/`, `/portfolio/`) and external URLs
  are kept as-is.

### /assets/ references

- Site-rooted references like `/assets/p3ng0s.png` do not resolve inside
  `blog-md/` (they live at repo root). The extractor copies every
  **referenced** file from `assets/` into `blog-md/assets/` (same
  filename), so banners/body images resolve in Obsidian.
- The markdown keeps the original `/assets/...` path as written; the HTML
  generation step serves them from the site root as today.

### sidebar.json schema

Per-post sidebar cards; **Categories cards are skipped** (they are just
in-page anchor navigation), and the boilerplate "Questions / Feedback" +
"Stickers & Donations" cards are **not stored** (regenerated from template).

```json
{
  "dwm-gestures": {
    "cards": [
      {
        "title": "Useful links",
        "links": [
          {"label": "full source code", "url": "https://gist.github.com/..."},
          {"label": "suckless website", "url": "https://suckless.org/"}
        ]
      },
      {
        "title": "p3ng0s",
        "image": "/assets/p3ng0s.png",
        "text": "p3ng0s.iso is a physical access red team platform...",
        "links": [
          {"label": "wiki", "url": "/rice/"},
          {"label": "repo", "url": "https://github.com/p3ng0s"}
        ]
      },
      {
        "title": "Similar content",
        "links": [{"label": "xvwm.sh", "url": "xvwm.html"}]
      }
    ]
  }
}
```

- Cards are stored in document order, skipping Categories and boilerplate.
- `image`, `text` and `html` are optional (most cards are plain link lists);
  `html` is a verbatim fallback for embeds that are not links/text/images
  (e.g. the tryhackme badge `<script>` embeds).

## Python tooling

Location: `_tools/` (implemented). Quick reference for a fresh context:

```bash
# audit one post / everything (review flagged items first)
python3 _tools/audit.py blog/foo.html
python3 _tools/audit.py

# convert posts (writes blog-md/ + sidebar.json + assets)
python3 _tools/extract_posts.py blog/foo.html   # single post
python3 _tools/extract_posts.py --all           # everything
python3 _tools/extract_posts.py --all --dry-run # report only
python3 _tools/extract_posts.py blog/foo.html --no-assets

# rip external images/banners to img/<post>/ and patch the .md refs
python3 _tools/localize_images.py --dry-run     # report only
python3 _tools/localize_images.py               # fetch + patch

# live-check every external URL referenced by posts + sidebar
python3 _tools/url_report.py [--timeout 25] [--workers 10]
```

Outputs: `blog-md/<post>.md`, `blog-md/img/<dir>/`, `blog-md/assets/`,
`blog-md/docs/`, `sidebar.json` (repo root), `_tools/extract-issues.json`,
`_tools/audit-report.csv`, `_tools/localize-manifest.json`,
`_tools/url-report.md` + `_tools/url-report.csv`.

### `extract_posts.py` — batch HTML -> MD converter

- Parse each `blog/*.html` with BeautifulSoup.
- Extract metadata (title, date -> frontmatter) and content body.
- Emit `blog-md/<basename>.md` and write sidebar cards to `sidebar.json`.
- **Asset migration**: for every post, copy the image dirs it references from
  `blog/img/<dir>/` to `blog-md/img/<dir>/` (same folder names, same file
  names). Files with identical names overwrite on re-runs; the per-dir
  `index.html` files (404 directory-listing guards) are not content and are
  skipped. Relative asset paths inside the markdown then resolve correctly
  from `blog-md/`.
- Code language detection: keyword/heuristic based (`import `, `def `, `#include`,
  `SELECT`, `curl`, shebangs, etc.); blocks below the confidence threshold are
  flagged for manual language assignment, not guessed.
- Convert `<video>` / images / tables / blockquotes to their markdown
  equivalents; iframes/script embeds and anchor-wrapped images follow the
  body conversion rules above.

### `localize_images.py` — external image ripper

- Scans `blog-md/*.md` for external image refs (`![...](https://...)`,
  `<img src="https://...">`), skipping fenced code blocks and
  `sidebar.json` (sidebar untouched — it gets redesigned later).
- Banners (first body image) → `img/<postname>/banner.<ext>`; other body
  images keep their original basename (duckduckgo proxy URLs resolve to
  the inner original's name).
- Fetches via curl (redirect-following, browser UA), validates magic
  bytes; failures are left external and reported.
- Idempotent (already-local files skipped) and the manifest
  (`_tools/localize-manifest.json`) is cumulative across runs.
- **Run it again after any re-extraction** — re-extraction restores the
  external URLs in the .md files.

### `url_report.py` — external URL live-check

- Collects every external URL from `blog-md/*.md` (outside code blocks)
  and `sidebar.json` (links, images, `html` embeds).
- Skips template chrome, writeup artifacts (private IPs, `x.x.x.x`,
  `domain.name`) and template placeholders (`${username}`, `{USERNAME}`).
- Live-checks with curl; rate-limited/bot-blocked results get a
  sequential retry, persistent anti-bot 403/429s are classified
  "presumed alive" rather than dead.
- Writes `_tools/url-report.md` (dead → blocked → redirects → ok →
  localized) + `_tools/url-report.csv` (url, status, code, final_url,
  locations, posts).

### `audit.py` — batch auditor & flagger

Produces a manual-review report (markdown + CSV) listing:

- Orphan image dirs: `blog/img/<dir>/` with no references from any post.
- Broken/missing image references (src points to nonexistent file).
- Img dir name vs post filename mismatches (mapping table).
- Malformed/unparseable dates (from the issues list above).
- Code blocks with uncertain language detection.
- Anything the converter could not confidently translate (raw HTML kept
  inline in the .md so nothing is silently lost).

### Workflow

1. Run `audit.py` first — review flagged items, fix what needs manual input.
2. Run `extract_posts.py` — generates `blog-md/` posts + `sidebar.json` +
   mirrored assets under `blog-md/img/`.
3. Run `localize_images.py` — rips external banners/images local and
   patches the .md refs.
4. Re-apply manual work a re-extraction resets: code-fence language tags,
   the wreath-report date, any hand-edits (see decision log).
5. Diff/check a few posts manually in Obsidian.
6. Future: markdown -> HTML generator regenerates `blog/*.html` from
   `blog-md/` (template + frontmatter + sidebar.json), plus RSS and blog
   index generation so no hand-editing is needed.

## Non-goals / remaining work

- No HTML regeneration pipeline implementation yet — only the markdown
  conversion, asset localization and audit tooling exist.
- No content rewriting/typo fixing — text is migrated verbatim; typos in
  source are documented, not corrected.
- `blog/index.html` and `rss/blog.xml` are not regenerated yet.
- Sidebar redesign is pending; current `sidebar.json` is kept as
  reference data only.

## Migration status

| post | state |
|------|-------|
| android-roms-ungoogle | converted (batch 1) |
| android-tasker-recon | converted (batch 1) |
| anonymous-tryhackme-writeup | converted (batch 1) |
| basic-antivirus-evasion | converted (batch 1) |
| batocera-linux | converted (batch 1) |
| big-boy-cert | converted (batch 1) |
| breaking-in-os | converted (batch 1) |
| building-dangerous-malware | converted (batch 1) |
| building-testing-machine | converted (batch 1) |
| burp-suite-to-notion | converted (batch 1) |
| certs-infosec | converted (batch 1) |
| checklists-cybersecurity | converted (batch 1) |
| citrix-pentest | converted (batch 1) |
| convertmyvideo-tryhackme-writeup | converted (batch 1) |
| cracking-with-radare | converted (batch 1) |
| create-arch-iso | converted (batch 2) |
| creating-arch-aur-package | converted (batch 2) |
| defcon-safe-mode-ctf | converted (batch 2) |
| docker-workstation | converted (batch 2) |
| doom-eyelander | converted (batch 2) |
| dwm-fibonacci-patch | converted (batch 2) |
| dwm-gestures | converted (batch 2) |
| dwm-keyboard-patch | converted (batch 2) |
| dwm-tint2-support | converted (batch 2) |
| flipper-zero-ducky-parser | converted (batch 2) |
| gamingserver-tryhackme | converted (batch 2) |
| generating-code-ai | converted (batch 2) |
| getting-into-ad | converted (batch 2) |
| github-tryhackme-action | converted (batch 2) |
| glinet-ctf | converted (batch 2) |
| gophish-setup-tutorial | converted (batch 3) |
| havoc-again | converted (batch 3) |
| havoc-c2-pythonapi | converted (batch 3) |
| havoc-extentions-indepth | converted (batch 3) |
| havoc-gui-advancements | converted (batch 3) |
| havoc-store-template | converted (batch 3) |
| havocui-widget-python | converted (batch 3) |
| heartbleed-tryhackme-writeup | converted (batch 3) |
| hiding-openvpn-traffic | converted (batch 3) |
| hunting-idor-recon | converted (batch 3) |
| ice-tryhackme-writeup | converted (batch 3) |
| ide-tryhackme | converted (batch 3) |
| ignite-tryhackme-writeup | converted (batch 3) |
| leosmith-wtf-origins | converted (batch 3) |
| lfi-tryhackme | converted (batch 3) |
| linkedin-marketing-workflow | converted (batch 4) |
| linkedin-osint | converted (batch 4) |
| lockpicking-intro | converted (batch 4) |
| metasploit-and-havoc | converted (batch 4) |
| mrrobot-tryhackme-writeup | converted (batch 4) |
| not-so-secure-boot | converted (batch 4) |
| ntdll_reconstruction | converted (batch 4) |
| offsec-review | converted (batch 4) |
| organisation-cybersecurity | converted (batch 4) |
| osint-for-non-technicals | converted (batch 4) |
| owasptop10-tryhackme-writeup | converted (batch 4) |
| p3ng0s-devlog-archconf | converted (batch 4) |
| p3ng0s-devlog-attackingwindows | converted (batch 4) |
| p3ng0s-devlog-dropbox | converted (batch 4) |
| p3ng0s-devlog-hashcat | converted (batch 4) |
| p3ng0s-release | converted (batch 5) |
| picklerick-tryhackme-writeup | converted (batch 5) |
| pwa-phishing | converted (batch 5) |
| random_xss_tools | converted (batch 5) |
| rubber-ducky-lazy-work | converted (batch 5) |
| throwback-tryhackme-writeup | converted (batch 5) |
| timetravel-website | converted (batch 5) |
| tinder-unblur-plug-in | converted (batch 5) |
| tropdrole-writeup | converted (batch 5) |
| ubuntu-touch | converted (batch 5) |
| ultimate-home-lab | converted (batch 5) |
| ultimate-resume-builder | converted (batch 5) |
| understanding-illegal-streaming | converted (batch 5) |
| vim-script-auto-edit | converted (batch 5, source malformed — see notes) |
| vulnversity-tryhackme-writeup | converted (batch 5) |
| wallpaper-gen | converted (batch 6) |
| websocket-mitm | converted (batch 6) |
| wifi-pineapple-advanced-phishing | converted (batch 6) |
| wifi-pineapple-evilap | converted (batch 6) |
| wifi-pineapple-karma | converted (batch 6, from uncommitted WIP) |
| wreath-report | converted (batch 6, date reconstructed) |
| xss-bomb | converted (batch 6) |
| xss-bomb-devlog1 | converted (batch 6) |
| xss-bomb-front-end | converted (batch 6) |
| xvwm | converted (batch 6) |
| weaponizing-chrome-native-messaging | converted (pilot) |

**All 86 posts converted (pilot + batches 1-6).** Final full-repo audit:
zero missing assets, zero template placeholders, zero unresolved language
flags, all 86 frontmatter dates ISO 8601.

**External-content phase complete** (localization + URL report):
39/43 external images ripped local, 8 embed placeholders inserted,
220 external URLs live-checked (see the broken URL report section below).

Open manual-review items:

- **Fix the 13 dead links** listed in `_tools/url-report.md` (dead section)
  — the point of the report: go through and patch/replace each in the .md
  files.
- **Hand-style the 8 embed placeholders**: 3 `[video](youtube)` (leosmith
  35, rubber-ducky 19, understanding-illegal-streaming 19), 2 `[embed]`
  (gophish 53 scribehow, wifi-pineapple-advanced-phishing 19 canva),
  3 `[gist]` links (building-testing-machine 71, gophish 27,
  rubber-ducky 53).
- **4 dead external images left in place** (originals gone): ice +
  vulnversity THM room-icon banners, tinder_0d tab-icon banner,
  docker-workstation's container diagram — replace or accept broken.
- Orphan img dirs `img/Lian_yu/` and `img/jurrasicpark/` (posts deleted,
  assets remain — decide keep/delete)
- `_tools/extract-issues.json` is overwritten by each extractor run — it
  reflects only the latest run, not cumulative state
- `linkedin-marketing-workflow` (batch 4) and `wifi-pineapple-karma`
  (batch 6) were converted from their uncommitted WIP `blog/*.html` versions
  (user request); their `blog-md/img/` mirrors include scribe/canva images
  not yet committed to `blog/img/`
- `vim-script-auto-edit` source HTML is malformed: the Stickers card, real
  closing prose, and the whole sidebar column are nested inside the content
  column. The .md body was manually reconstructed in batch 5: prose kept
  verbatim; duplicated boilerplate cards, HTML comment markers
  (`<!-- Categories Widget -->`, `<!-- Simple add -->`, `<!-- Contact -->`)
  and the sidebar blob dropped. The XSS_BOMB card is stored in `sidebar.json`
  as normal. The only post with this defect.

## Verification checklist (per converted post)

1. `blog-md/<name>.md` has the same basename as the source `.html`
2. Frontmatter parses: title / date (ISO) / category / description
3. First body line is the banner image
4. All `img/` references resolve inside `blog-md/`
5. Code fences intact; flagged languages assigned manually
6. `sidebar.json` entry matches the post's sidebar cards
7. No template chrome leaked into the body (footer/scripts/boilerplate)
8. No external image refs outside code blocks, except the 4 documented
   dead ones (ice, vulnversity, tinder-unblur banners,
   docker-workstation container diagram)

## Decision log

| decision | choice |
|----------|--------|
| Old date text in frontmatter | dropped; ISO 8601 `date` only |
| Sidebar data location | `sidebar.json` at repo root |
| Sidebar Categories card | skipped (in-page anchors, not content) |
| Boilerplate sidebar cards | not stored; regenerated from template |
| Site-rooted `/assets/` refs | copied into `blog-md/assets/` |
| Internal post links | keep `.html` hrefs verbatim (round-trip safe) |
| Code languages | auto-detect; uncertain blocks flagged, not guessed |
| Dates source of truth | post body `Created on ...`, normalized to ISO |
| Missing/incomplete dates | flagged for manual reconstruction (RSS/git) |
| Typos in content | preserved verbatim, never "fixed" |
| Vault root | `blog-md/` opened as the Obsidian vault root |
| `/blog/img/...` site-absolute asset paths | normalized to `img/...` in md (identical URL when served from `/blog/`, resolves inside the vault) — done in `mdconvert.py:normalize_src` |
| `wreath-report` missing year | reconstructed as `2021-04-16` from `rss/blog.xml` pubDate (Fri. 16 Apr 2021, weekday consistent with source text); set manually in frontmatter — a re-extraction would reset it (no date-override mechanism) |
| Keyword category inference | can mis-assign, not just default; `categories.json` overrides always win (e.g. `github-tryhackme-action` was auto-inferred `writeup` from its filename, corrected to `softwaredev` in batch 4) |
| External images/banners | ripped locally via `_tools/localize_images.py`; banners → `img/<postname>/banner.<ext>`, body images keep original basename; failed rips (dead originals) left external; **re-extraction wipes the patches — re-run the script after any re-extract** |
| `<iframe>` embeds | `[video](youtube watch url)` for youtube/nocookie (start= → &t=), `[embed](src)` for others (scribehow/canva) — hand-styled later; done in `mdconvert.py:embed_md` |
| gist `<script>` embeds | plain `[gist](gist page url, .js stripped)` links |
| anchor-wrapped images `<a><img></a>` | converted to linked-image markdown `[![alt](src)](href)` |
| Sidebar card link losses | accepted broken by design (wreath "The Team" drive link, "Book a phishing campaign" freelance CTA — the freelance page itself is 404 anyway); sidebar will be fully redesigned; `sidebar.json` kept as reference |
| Manual language tags / rip patches / wreath date | live in the .md files; any post re-extraction resets them — re-apply (or re-run `localize_images.py`) afterwards |

## End-of-project deliverable: broken URL report

At the end of the project I want a consolidated report of **every
externally-hosted URL** used by the blog posts — external links in the body
(`https://...` hrefs), hotlinked images (tryhackme s3, raw.githubusercontent,
etc.), sidebar/JSON link cards, `<script>`/`<iframe>` embeds (youtube, THM
badges, ...) — i.e. anything hosted online that is not local to this repo.

Each URL gets a live HTTP check, and the report lists:

- the URL
- the post(s) referencing it
- its status (dead / redirect / ok)
- the source location (body link, banner, image embed, sidebar)

So I can then go through that list and fix every post that references
broken/dead external content.

**Done** (external-content phase): `_tools/url_report.py` generates
`_tools/url-report.md` + `_tools/url-report.csv`. Results: 220 URLs
live-checked — 13 dead, 22 redirects (benign domain moves: twitter→x,
notion→notion.com, docs.hak5→documentation.hak5, flipperzero.one→flipper.net,
tcm-sec academy, tools.ietf→rfc-editor, owasp wstg, archiso casing, ...),
156 ok, plus anti-bot-blocked hosts (stackoverflow, medium, linkedin, npm,
tracelabs, hak5 forums...) classified as "presumed alive". 39/43 external
images were ripped local (see `_tools/localize-manifest.json`); the 4 rip
failures are dead originals (ice + vulnversity THM room icons, tinder_0d
tab-icon, docker container diagram) left external and documented.

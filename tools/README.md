# tools

Scratch tooling from opencode sessions — the bot-proof research and build
helpers, kept here so future sessions don't re-solve the same problems.

## Why this folder exists

During heavy research runs (e.g. course-ripper builds) the webfetch tool gets
bot-walled fast: DuckDuckGo (html + lite), Mojeek, SearXNG and Wikipedia all
rate-limit or captcha automated fetches after a handful of queries, and plain
curl gets JS-challenged. A **real browser via Playwright** passes most of
those walls, and YouTube search works straight through once consent cookies
are preloaded. These tools wrap that fix.

## Tools

| Tool | What it does |
|---|---|
| `search.py` | Web search in a real browser. Modes: `yt` (YouTube), `ddg` (3 endpoints), `bing` (decodes `/ck/` redirects), `g` (Google, EU consent handled), `all`. Prints `title<TAB>url` rows per query. |
| `urlcheck.sh` | Status-checks URLs (embeds, images, pages) with curl — verify before embedding. |
| `build_course.py` | Splices a `course-data.js` into the skool template → single-file course. Positional splice (never searches for the END marker text — it also appears in the template's instructional comment and will mis-slice). |
| `audit_course.js` | Pre-ship schema audit for skool courses: ids, sections, word budgets, allowed classes, callout/c-label pairing, checklist checkbox pairing, template-literal and closing-script safety. |
| `sync_skills.py` | Syncs the skill catalogs: reads `skills/catalog.toml` (`tagline` / `tagline_web` / `accent`) and wires every skill into the root README table + the site `SKILLS` array. Auto-derives missing catalog blocks (tagline from the description head, accent from the palette), audits frontmatter + folder READMEs. `--check` = audit-only, exits 1 on drift. |
| `set_vibe_tax.py` | Sets a vibecoded tool's price in every vibe-tax spot at once: the folder README `*It cost me X$ to vibecode!*` line, the root README table row and its recomputed Total, and the site card's `tax:` field. `--list` prints the ledger, `--check` reports drift without writing, `--row`/`--line` target edition rows (aspx-webshell's cringe variant). |

## One-time setup

```bash
pip install playwright
python3 -m playwright install chromium
```

## Typical session

```bash
cd tools

# research loop (bot-proof)
./search.py yt "some tutorial you need" "some other topic"

# verify every embed candidate before pasting it into a module
./urlcheck.sh "https://www.youtube.com/embed/XXXXXXXXXXX" "https://example.com/image.jpg"

# ship a course (template resolved from the repo copy at vibe/skool/)
node audit_course.js ../<course-folder>/course-data.js
./build_course.py ../<course-folder>/course-data.js -o ../<course-folder>/index.html

# drop a new skill and wire it everywhere (catalog copy lives in skills/catalog.toml)
./sync_skills.py             # README table + site SKILLS array + derived catalog blocks
./sync_skills.py --check     # audit-only, exits 1 on drift
```

## Notes

- `search.py` reuses one browser across all queries in a run — batch your
  queries in one invocation.
- `bing` and `g` results depend on IP reputation; if an engine returns junk,
  another mode usually still works. `yt` is the most reliable by far.
- `build_course.py` falls back to the raw GitHub template URL when the repo
  copy is missing, so the tools also work outside this repo.
- The skills under `skills/` stay generic and self-contained — this folder is
  the local workaround for environments that bot-wall automated fetches.
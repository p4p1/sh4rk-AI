# AGENTS.md

Personal playground repo for AI stuff — master prompts, AI skill definitions, vibecoded tools, full courses. The main objective is **workflows**: repeatable AI pipelines that turn a session into a shipped artifact. The course factory is the one proven pipeline so far — courses are one output of it, not what this repo is about. More pipelines will follow (the report pipeline is the likely next).

## Repo layout

| Path | What it is |
|---|---|
| `skills/` | AI skill / system-prompt definitions (one folder per skill: `SKILL.md` + `README.md` rundown). e.g. `skills/report-writer/` is a senior pentester report-writer agent, `skills/course-ripper/` is a curriculum generator targeting the `vibe/skool` template, `skills/blog-helper/` is Leo's blog post review + LinkedIn distribution prep skill. opencode loads them via `skills.paths` in `opencode.json`. |
| `templates/` | `master_prompt.md` — the canonical template for building new prompts/skills (context, coding conventions, project sections, constraints). New skills should follow its structure. |
| `vibe/` | Vibecoded tools. One folder per tool, each with its own `README.md` + source. Existing: `aspx-webshell`, `ilo-probe`, `tmux-foumri`, `undertow`, `skool`, `dossier` (single-file pentest report template — the presentation half of the report-writer skill: its engine derives the findings table, the risk chart and CVSS recompute from the data block). |
| `projects/` | Documentation-only wing for bigger AI projects built outside this repo (whole-Obsidian-vault rebuild, blog migration in + back out). One folder per project: `PROJECT.md` (the context-reset handoff the work sessions ran against) + a README with the vibe tax + any tooling that shipped with the project. The real things live outside the repo. Private repo names were **redacted** from the handoffs before publishing — never paste them back in. Taxes live in the root README's bigger-project vibe tax table. |
| `docs/` | Finished interactive courses, built by `skills/course-ripper` against the `vibe/skool` template. Also the GitHub Pages root: `docs/index.html` is the site landing page — the **sh4rk-AI playground**, course-first: courses on top, then vibe-coded project cards and skill cards linking back to GitHub. Entries live in three JS arrays: `COURSES` (one per course), `PROJECTS` (vibe tools, with screenshots from `docs/shots/`), `SKILLS`. One folder per course: single-file course HTML + thorough `README.md`. Version-pinned when the content tracks one exact product version — `p3ng0s-v1-tutorial` covers the p3ng0s.iso currently online; if that OS ever ships a V2, it gets a new folder, not an edit. |
| `docs/shots/` | Screenshot strip images for the landing page's project cards, one PNG per tool (`<tool>.png`). Missing shots degrade to a `// screenshot soon` placeholder on the card — the page never breaks waiting for art. |
| `res/` | Logo and other assets. |
| `tools/` | Session helpers for AI work: bot-proof web search (`tools/search.py`), URL status checker, skool course splicer + schema audit, skill catalog sync (`tools/sync_skills.py`), vibe tax setter (`tools/set_vibe_tax.py`). See `tools/README.md`. |
| `claude/` | **Gitignored personal backup folder. Ignore it entirely. Do not read, edit, or reference anything in there.** |

## Content domain

Most content here is offensive-security oriented (red teaming, pentest tooling, webshells, recon). Everything is lab / authorized-engagement material — treat it accordingly and keep the "authorized targets only" framing that the existing tools carry.

## Conventions

- New skill → `skills/<name>/` containing a `SKILL.md` with frontmatter (`name` matching the folder + a trigger-minded `description` — required, opencode filters skills without one) and a small `README.md` rundown. Body structured like `template/master_prompt.md` (Who you are → Coding convention → Who you are talking to → The project → Constraints). See `skills/report-writer/` for a filled-in example. Catalog copy lives in `skills/catalog.toml` (`tagline` for the README table, optional `tagline_web` for the site card, optional `accent`) — after dropping the folder, run `python3 tools/sync_skills.py`: it wires the root README table and the `docs/index.html` SKILLS array, derives a tagline + accent if the catalog block is missing, and audits frontmatter and folder READMEs. `--check` is the audit-only mode.
- **Skills are meant to be portable** — they may get pasted into other AI systems outside this repo. Keep them self-contained: no relying on other skills in the repo, and reference repo assets (like the skool template) by their raw GitHub URL (`https://github.com/p4p1/sh4rk-AI/raw/main/...`), not disk paths.
- New vibe project → `vibe/<name>/` with a thorough `README.md` (look at existing ones: usage, options, output, operational notes, legal note). Fun title + "It cost me X$ to vibecode!" tagline is the house style — and set the tax with `python3 tools/set_vibe_tax.py <name> <price>`: one command wires the folder README tax line, the root `README.md` table row + recomputed Total, and the site card. Ask the user for the price — it's their API bill, never guess it.
- New course → `docs/<name>/` (version-pinned: `docs/<name>-v<N>-tutorial/`) built with `skills/course-ripper` — its build order is mandatory: TOC approval gate before any research or writing, research loop per module, master checklist derived last from the finished modules, schema audit before ship. The deliverable is a copy of `vibe/skool/template.html` with only the `COURSE-DATA` block replaced, plus a thorough `README.md`. Version-pin the folder and say in the README which exact version of the product the course tracks. Version-sensitive facts (CVEs, firmware builds, tool versions) are fetched at build time — CVE data via the NVD REST API (`services.nvd.nist.gov`), never memory — and the course README states the research snapshot date, because that content rots. Assets: hotlink from the target site when the course will be hosted there (keeps it one file); local copies only for offline dev. Tweaks to the engine *inside the course copy* are allowed (e.g. forced default theme, extended `THEME_PROPS`) — the shared template never changes, and regenerating course content only ever touches the `COURSE` object. See `docs/p3ng0s-v1-tutorial/` for the filled-in example.
- **Catalog sync, all three places** — a new or updated course, vibe tool or skill touches three catalogs: the root `README.md` tables, the `docs/index.html` arrays, and the item's own folder README. Update all three in the same change or they drift. For skills this is automated by `tools/sync_skills.py` (source of truth: `skills/catalog.toml`); for vibe tools the tax portion is automated by `tools/set_vibe_tax.py`; the rest for courses and vibe tools is still hand-synced. A new vibe tool also drops its card screenshot in `docs/shots/<tool>.png`.
- **README vs website, two audiences** — the root `README.md` is the repo view (AI skills + vibecoded projects focus); `docs/index.html` is the course-first playground view. Same catalog, different front doors — keep both true.
- **C coding style** (from the template, applies to any C project here):
  - Never `goto`, ever. Proper return-case management instead.
  - No `typedef` — not for structs, not for function pointers. Everything inline and explicit.
  - Align function names, variables, and return status at the same indent level (see the snippet in `template/master_prompt.md`).
  - Condense code into tight logic blocks; avoid sprawling functions.
  - No `switch/case` unless obviously the better solution; no big if/else forests.
  - Max 2 nested loops — beyond that, split into functions.
- Bash projects: pure `bash` + the target binary, no plugins/deps, single file preferred (see `vibe/tmux-foumri`).
- Python projects: stdlib only unless there's a real reason not to be (see `vibe/ilo-probe`).
- Web/HTML projects: single file, zero external dependencies (no CDNs, no web fonts — system font stacks), must work from `file://` offline (see `vibe/skool`, `vibe/dossier`). Wherever possible, keep the engine generic and the payload data in one clearly marked paste-block (skool's `COURSE-DATA` markers, dossier's `REPORT-DATA` markers) so an AI can regenerate the content without touching logic. Verify renders headless with `chromium --headless --dump-dom` + `--screenshot` — and assert on the rendered region between known markers, not the whole dump: dump-dom serializes the `<script>` source too, so greps over the full dump will match the engine's own strings and produce fake failures.

## The pipeline pattern

The course pipeline (course-ripper + skool template + `tools/audit_course.js` + `tools/build_course.py`) is the repo's one proven factory. New pipelines (the report pipeline is the likely next: f0urm1 scrollback + LOOT evidence → `findings.toml` → report-writer) should reuse its grammar instead of inventing structure. The report pipeline's presentation end already exists: `vibe/dossier` renders report-writer output into a branded, print-ready deliverable — content merges into its `REPORT` object, nothing else in the file moves. CVSS vectors arrive in the skill's literal format (`AV:N / AC:L / ... → 9.8`) — parsers must tolerate that, and dossier's engine recomputes the score from the vector to catch mismatches.

- **Data contract** — one clearly marked payload block/file; regeneration only ever touches it (`COURSE` object today, `findings.toml` someday). Approved work is a checkpoint and is never re-fed.
- **Approval gates** — humans sign off on the facts (TOC, candidate findings) before any derivative prose is written. Gating is the cheap phase; catch scope changes there.
- **Derivative artifacts written last** — master checklists, executive summaries are derived from finished content, never from the outline. Written early, they hallucinate things the content doesn't actually say.
- **Executable audit** — format rules get enforced by a `tools/` script, not by prompt discipline (`audit_course.js` is the model). Anything the model can be trusted to *check*, code should check — e.g. CVSS recompute, severity bands, evidence-quote existence.
- **Reduce before the model** — raw material (scrollback, nmap output, subnet dumps) is parsed by code into small structured records first; the AI only ever sees reduced, scoped slices. Keeps calls cheap and makes hallucinated findings filterable by mechanical quote-existence checks.

## Git

- Commit messages are casual and lowercase — `lol new vibez`, `wow`, `cool new pentest reports`. Match the energy.
- Don't commit anything into `claude/` (it's gitignored for a reason).
- No CI, no lint setup, no tests framework — it's a playground. Verify scripts by running them.

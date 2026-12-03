# AGENTS.md

Personal playground repo for AI stuff. No real objective — master prompts, AI skill definitions, vibecoded tools, full courses. That is all.

## Repo layout

| Path | What it is |
|---|---|
| `skills/` | AI skill / system-prompt definitions (one folder per skill: `SKILL.md` + `README.md` rundown). e.g. `skills/report-writer/` is a senior pentester report-writer agent, `skills/course-ripper/` is a curriculum generator targeting the `vibe/skool` template. opencode loads them via `skills.paths` in `opencode.json`. |
| `template/` | `master_prompt.md` — the canonical template for building new prompts/skills (context, coding conventions, project sections, constraints). New skills should follow its structure. |
| `vibe/` | Vibecoded tools. One folder per tool, each with its own `README.md` + source. Existing: `aspx-webshell`, `ilo-probe`, `tmux-foumri`, `undertow`, `skool`. |
| `docs/` | Finished interactive courses, built by `skills/course-ripper` against the `vibe/skool` template. Also the GitHub Pages root: `docs/index.html` is the course-picker landing page — every new course gets an entry in its JS `COURSES` array. One folder per course: single-file course HTML + thorough `README.md`. Version-pinned when the content tracks one exact product version — `p3ng0s-v1-tutorial` covers the p3ng0s.iso currently online; if that OS ever ships a V2, it gets a new folder, not an edit. |
| `res/` | Logo and other assets. |
| `tools/` | Session helpers for AI work: bot-proof web search (`tools/search.py`), URL status checker, skool course splicer + schema audit. See `tools/README.md`. |
| `claude/` | **Gitignored personal backup folder. Ignore it entirely. Do not read, edit, or reference anything in there.** |

## Content domain

Most content here is offensive-security oriented (red teaming, pentest tooling, webshells, recon). Everything is lab / authorized-engagement material — treat it accordingly and keep the "authorized targets only" framing that the existing tools carry.

## Conventions

- New skill → `skills/<name>/` containing a `SKILL.md` with frontmatter (`name` matching the folder + a trigger-minded `description` — required, opencode filters skills without one) and a small `README.md` rundown. Body structured like `template/master_prompt.md` (Who you are → Coding convention → Who you are talking to → The project → Constraints). See `skills/report-writer/` for a filled-in example.
- **Skills are meant to be portable** — they may get pasted into other AI systems outside this repo. Keep them self-contained: no relying on other skills in the repo, and reference repo assets (like the skool template) by their raw GitHub URL (`https://github.com/p4p1/sh4rk-AI/raw/main/...`), not disk paths.
- New vibe project → `vibe/<name>/` with a thorough `README.md` (look at existing ones: usage, options, output, operational notes, legal note). Fun title + "It cost me X$ to vibecode!" tagline is the house style — and update the vibe tax table in the root `README.md` when a new tool lands.
- New course → `docs/<name>/` (version-pinned: `docs/<name>-v<N>-tutorial/`) built with `skills/course-ripper` — its build order is mandatory: TOC approval gate before any research or writing, research loop per module, master checklist derived last from the finished modules, schema audit before ship. The deliverable is a copy of `vibe/skool/template.html` with only the `COURSE-DATA` block replaced, plus a thorough `README.md`. Version-pin the folder and say in the README which exact version of the product the course tracks. Assets: hotlink from the target site when the course will be hosted there (keeps it one file); local copies only for offline dev. Tweaks to the engine *inside the course copy* are allowed (e.g. forced default theme, extended `THEME_PROPS`) — the shared template never changes, and regenerating course content only ever touches the `COURSE` object. See `docs/p3ng0s-v1-tutorial/` for the filled-in example.
- **C coding style** (from the template, applies to any C project here):
  - Never `goto`, ever. Proper return-case management instead.
  - No `typedef` — not for structs, not for function pointers. Everything inline and explicit.
  - Align function names, variables, and return status at the same indent level (see the snippet in `template/master_prompt.md`).
  - Condense code into tight logic blocks; avoid sprawling functions.
  - No `switch/case` unless obviously the better solution; no big if/else forests.
  - Max 2 nested loops — beyond that, split into functions.
- Bash projects: pure `bash` + the target binary, no plugins/deps, single file preferred (see `vibe/tmux-foumri`).
- Python projects: stdlib only unless there's a real reason not to be (see `vibe/ilo-probe`).
- Web/HTML projects: single file, zero external dependencies (no CDNs, no web fonts — system font stacks), must work from `file://` offline (see `vibe/skool`). Wherever possible, keep the engine generic and the payload data in one clearly marked paste-block (skool's `COURSE-DATA` markers) so an AI can regenerate the content without touching logic.

## Git

- Commit messages are casual and lowercase — `lol new vibez`, `wow`, `cool new pentest reports`. Match the energy.
- Don't commit anything into `claude/` (it's gitignored for a reason).
- No CI, no lint setup, no tests framework — it's a playground. Verify scripts by running them.

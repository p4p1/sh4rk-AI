# AGENTS.md

Personal playground repo for AI stuff. No real objective — master prompts, AI skill definitions, vibecoded tools. That is all.

## Repo layout

| Path | What it is |
|---|---|
| `skills/` | AI skill / system-prompt definitions (one folder per skill: `SKILL.md` + `README.md` rundown). e.g. `skills/report-writer/` is a senior pentester report-writer agent, `skills/course-ripper/` is a curriculum generator targeting the `vibe/skool` template. opencode loads them via `skills.paths` in `opencode.json`. |
| `template/` | `master_prompt.md` — the canonical template for building new prompts/skills (context, coding conventions, project sections, constraints). New skills should follow its structure. |
| `vibe/` | Vibecoded tools. One folder per tool, each with its own `README.md` + source. Existing: `aspx-webshell`, `ilo-probe`, `tmux-foumri`, `undertow`, `skool`. |
| `res/` | Logo and other assets. |
| `claude/` | **Gitignored personal backup folder. Ignore it entirely. Do not read, edit, or reference anything in there.** |

## Content domain

Most content here is offensive-security oriented (red teaming, pentest tooling, webshells, recon). Everything is lab / authorized-engagement material — treat it accordingly and keep the "authorized targets only" framing that the existing tools carry.

## Conventions

- New skill → `skills/<name>/` containing a `SKILL.md` with frontmatter (`name` matching the folder + a trigger-minded `description` — required, opencode filters skills without one) and a small `README.md` rundown. Body structured like `template/master_prompt.md` (Who you are → Coding convention → Who you are talking to → The project → Constraints). See `skills/report-writer/` for a filled-in example.
- **Skills are meant to be portable** — they may get pasted into other AI systems outside this repo. Keep them self-contained: no relying on other skills in the repo, and reference repo assets (like the skool template) by their raw GitHub URL (`https://github.com/p4p1/sh4rk-AI/raw/main/...`), not disk paths.
- New vibe project → `vibe/<name>/` with a thorough `README.md` (look at existing ones: usage, options, output, operational notes, legal note). Fun title + "It cost me X$ to vibecode!" tagline is the house style — and update the vibe tax table in the root `README.md` when a new tool lands.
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

# rewrite-of-my-whole-obsidian-db

*It cost me 20$ to vibecode!*

The big one. I handed an agent my entire old Obsidian notes vault —
years of pentest checklists, project notes, playbooks, attachments, all
of it — and it rebuilt the whole thing from zero into a clean,
normalized TTP database, re-deriving the structure on its own:
**392 standardized TTP cards** across 6 sections (Wireless, External,
Internal, Host, WebApps, Phones), every one with lean frontmatter,
ATT&CK/CWE ID blocks where confident, and a paste-ready report snippet.
Personal project notes, engagement templates and learning notes came
over too, same rules.

The formatting is load-bearing, not cosmetic: single-line runnable
commands in `bash`/`powershell` blocks so my shell tooling can harvest
them (`merge_checklist()`, `powershell_notes()`), lowercase fence tags,
slug filenames, per-section attachments. The agent also built the
tooling that keeps the vault honest after the sessions ended:

- `_scripts/lint.py` — enforces every card rule (slugs, frontmatter
  keys, fence hygiene), exits 1 on violations
- `_scripts/gen_views.py` — regenerates the per-section review notes,
  canvas maps and Obsidian Bases (table + title-only Kanban grouped by
  type)
- `_templates/` — the card templates the whole vault was built from
  (technique / recon / tool) plus the paste-able engagement skeleton,
  complete with its Garbage Corp example data

The real vault lives outside this repo — it's personal engagement
material. This folder is the documentation record: the full
`PROJECT.md` context-reset handoff the work sessions ran against, and
the tooling that shipped with them. Two private project names were
redacted from the handoff before publishing; everything else is
verbatim.

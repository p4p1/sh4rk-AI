# TTP DB — Project Handoff / Status

Independent work vault: `~/Documents/ttp-db/` (Obsidian; kanban + vimium
plugins; no git). TTP cards live under `ttp/`, personal projects under
`project/`. Scripts are portable (derive vault path from their location) —
the vault can be moved as a whole as long as it stays the vault root.
Source (FROZEN — never modify): `~/Documents/notes/` in the old notes vault
(Checklists → ttp/, Projects → project/).
This file is the single source of truth for a fresh session: read it fully,
then continue the REMAINING WORK at the bottom. `AGENTS.md` (vault root)
is the distilled agent-facing version of these rules — keep both in sync
when conventions change.

## What this project is

Porting a personal pentest TTP checklist (Obsidian vault with MAKE.md cards)
into a clean, normalized DB vault. Cards are standardized, linted, and
auto-viewed (Bases table + title-only Kanban grouped by type, canvas map,
one-scroll review note). The DB feeds shell tooling: bashrc `merge_checklist()`
and dmenu `powershell_notes()` harvest single-line commands from
```bash/```powershell blocks — the formatting rules below exist to keep that
harvest clean. (Cutover of the bashrc/dmenu/loot-sync paths is the USER's
own work — do not touch it in sessions.)

## Current state (all linted, views generated, attachments resolved)

| Section | Cards | Notes |
|---|---|---|
| `ttp/Wireless/` | 43 | pilot; contextual type vocab (WPA/2, WEP, WPS, EAP, MITM, rogue-AP, cracking, setup, recon, tool, misc); `hardware:` key |
| `ttp/1-External/` | 37 | 20 full + 17 Backlog stubs; phase vocab |
| `ttp/2-Internal/` | 86 | 69 full + 17 Backlog stubs; merges done (LAPS, PrintNightmare, Constrained Delegation trimmed) |
| `ttp/3-Host/` | 65 | 40 full + 25 Backlog stubs; ATT&CK IDs where confident |
| `ttp/4-WebApps/` | 91 | 45 full + 46 script-generated Backlog stubs; **user's own web vocab kept** (input, client-side, logic, session, discovery, login, header, api, tls, error, uri); **CWE-only ID blocks, NO ATT&CK in WebApps** |
| `ttp/5-Phones/` | 70 | 10 full + 60 script-generated Backlog stubs; **MASVS vocab kept, lowercased** (authentication, code, cryptography, network, platform, privacy, resilience, storage) + setup/bypass; no ID blocks (Wireless precedent); **reviewed + approved by user** |

Total: 392 TTP cards, all 6 sections reviewed + approved. Old covers
(`External.md`, `Host.md`, ..., `Phones.md`) died;
WebApps cover content survived as `ttp/4-WebApps/burp-setup.md`.
View artifacts are A/B-SPLIT for an experiment (user picks a winner later):
section views (`.base`) live in `ttp/base/`, section maps (`.canvas`) in
`ttp/canvas/` — both filter/point vault-relative, so location is free.
The loser of the experiment gets deleted + removed from gen_views.py.

## Conventions (locked by user — do not re-litigate)

- **Card templates**: `_templates/technique-card.md` (1. Check if vulnerable /
  2. Exploit / 3. Report snippet), `recon-card.md`, `tool-card.md`.
- **Frontmatter**: lean — `type`, `status` (Backlog | Not started | In progress |
  Done), `platform`, `tools`, optional `hardware`. NO sticker/color/banner.
- **ID block** (body top, not frontmatter): `**ATT&CK:** <TID>` + `**CVSS:**`
  — only where confident; Internal/Host use ATT&CK, WebApps uses **CWE only**,
  Wireless has none.
- **Report snippet** = Description + Impact + external References ONLY.
  No remediation, no severity/affected/evidence (those live in engagement
  reports). Report snippets only on cards that produce findings.
- **Platform tags**: `[Multi]` everywhere — EXCEPT `3-Host` which uses
  `[Windows, Linux]` (user request, for platform-grouped Kanban filtering).
  Other values in use: [AD], [Windows, AD], [Linux, AD], [AWS], [M365],
  [IPsec], [Java], [OT], [ILO].
- **Filenames/slugs**: lowercase, spaces→`-`, ASCII (`&`→`and`, `→`→`to`,
  punctuation dropped). Slug = card identity: image prefixes + wikilinks.
  Fix source typos when porting (memership→membership, Keroboast→Kerberoast,
  BruteFroce→brute-force, Protectoin→Protection...).
- **Attachments**: per-section `attachments/`, named
  `<slug>-<nn>-<desc>.png`. Source images: `notes/Checklists/res/` (and
  `res/Host/`), pasted images often in `notes/Attachements/`.
- **Code-block rules** (STRICT, lint-enforced): every fence has a lowercase
  language tag; `bash`/`powershell` blocks = single-line runnable commands
  only — no comments, no output, no continuations, no script bodies (scripts
  go in `text` blocks); output goes in `text`; placeholders `$UPPERCASE`
  ($IP, $DOMAIN, $BSSID, $C2_HOST...). Havoc console commands are tagged
  `text`, NOT powershell.
- **Stubs**: port as Backlog skeletons (frontmatter + one-liner + `<to fill>`
  sections). Content untouched.
- **Merges already done**: see plan log. Known source dupes handled:
  LAPS trio, printnightmare×2, Prototype pollution, Host/AD/IPv6/ClearText
  folded into Internal, External/Wireless dropped, RDP mitm→rdp-mitm-seth
  (basename collision), Host "LAPS Enumeration" was actually WDigest →
  `3-Host/wdigest-clear-text-credentials.md`.
- Obsidian may rewrite frontmatter inline lists to block style (`key:\n- x`) —
  valid YAML, don't "fix" it.

## Tooling (in `_scripts/` — portable, vault path derived from script location)

- `lint.py` — TTP card rules (slugs, frontmatter keys, status values,
  bash/powershell hygiene) enforced **inside `ttp/` only**; fence-tag
  presence/case and embed resolution enforced **vault-wide**. Exit 1 on
  violations. Run after every batch: `python3 _scripts/lint.py`
  (skips `_`-prefixed files and PROJECT.md — meta files, not cards)
- `gen_views.py <Section>` — regenerates `ttp/<Section>/_review.md` (all
  cards embedded in full), `ttp/canvas/<Section>.canvas` (grouped by
  type), `ttp/base/<Section>.base` (2 views: File list table + title-only
  Kanban grouped by type, `type != null` filter hides utility notes; the
  not-image filter lives in the table view). Run after every section:
  `python3 _scripts/gen_views.py 3-Host`
- TYPE_ORDER in gen_views.py holds all vocab; types not in it sort last.
- Root `birds-eye-view.canvas` is a USER-maintained dashboard (views links,
  website kanban, p3ng0s + project docs, l-n-d contents) — never
  generated or overwritten by scripts.
- Stub generation pattern: python script with a mapping table
  (slug, type, platform, id-line, one-liner) → template. Used for WebApps
  (46), Host (25) and Phones (60).

## Style reference cards (read 2-3 before porting TTPs)

- Technique: `ttp/2-Internal/kerberoasting.md`, `ttp/4-WebApps/sql-injection.md`
- Recon/procedure: `ttp/Wireless/capture-handshake-with-clients.md`
- Tool: `ttp/3-Host/havoc-command.md`
- Stub: `ttp/4-WebApps/ldap-injection.md`, `ttp/3-Host/suid.md`
- Full walkthrough w/ lab values kept: `ttp/2-Internal/rbcd.md`

## Project area (`project/<name>/`) — ported from old vault `Projects/`

Personal project notes, NOT TTP cards: no type/status frontmatter, no
ID blocks, no report snippets. Rules that DO apply: slug filenames,
NO sticker/color frontmatter (strip MAKE.md remnants), kanban boards
(`kanban-plugin: board`) kept as-is with board name (TODO.md/Kanban.md),
code blocks follow the same fence rules (lowercase tag, single-line
bash/powershell, output in `text`), attachments per project in
`project/<name>/attachments/` named `<slug>-<nn>-<desc>.png`. Kanban +
vimium plugins installed in the vault for the boards.

## Tracker area (`tracker/todo/`)

Personal todo cards. Frontmatter: `status` (todo | in-progress | done —
NOTE: different vocab from TTP statuses) + `completed` date (YYYY-MM-DD,
only on done items; empty while open).
Views in `tracker/todo.base` (File list table + status-grouped
Kanban, groupOrder todo → in-progress → done). Lint: these live outside
`ttp/` so TTP card rules don't apply; keep fence rules anyway.

## Remaining work

1. **Project port batches** (same workflow as TTP sections: read →
   port → attachments → lint → report table → user review):
   1. ~~`project/Website/`~~ DONE — 7 files + 2 attachments, kanban board
      kept (color/sticker stripped), log/curl/output fenced, 0-byte
      `Untitled.md` dropped; lint clean. Awaiting user review.
   2. ~~`project/p3ng0s/`~~ DONE — 9 files (p3ng0s.md, git-appocalypse.md,
      Kanban + documentation/{documentation, drop-box, live-iso,
      os-maintenance, talk-preparation, windows-vm-setup}), 46 attachments
      (45 images incl. wallpapers + openvpn-install.sh script embed kept).
      Fence fixes (leading-space tags, `Bash`→`bash`, registry → `text`,
      tree listings bash→text, `VB.Net`→`powershell`); unreferenced res/
      images not copied; lint clean. Awaiting user review.
   - ~~`project/<redacted>`~~ DONE — 16 files ported (empty `Documentation.md`
     cover dropped) in a subfolder documentation structure, kanban board
     kept, 3 attachments, fence fixes; lint clean. Awaiting user review.
   - ~~`project/<redacted>`~~ DONE — 7 files ported (kanban + subfolder
     documentation incl. 3 empty topic placeholders kept; empty
     `Documentation.md` cover dropped); `nslookup <your domain>` →
     `nslookup $DOMAIN`; lint clean. Awaiting user review.
   3. ~~`project/Food/`~~ DONE — 2 recipes (big-man-wurst, p4p1s-special)
      + 11 attachments from `notion_bcp/`; empty `Food.md` cover dropped;
      lint clean. Awaiting user review.
   - `Book` NOT ported — legacy, dropped by user decision. `Untitled.md`
     at old `Projects/` root was 0 bytes, dropped.

**All project batches ported.** Remaining: user's TTP idea (pending their
spec), then Engagements LAST.
2. **TTPs — user's own idea, pending**: user is planning something for the
   TTP area in their head; wait for their spec, don't preempt it.
3. **Engagements — LAST**: `Engagements/` area + `cardgen` (modeled on old
   vault `generator.py`), only after everything else is settled. Master
   cards never mutated per client.
   - TEMPLATE SKELETON EXISTS: `_templates/engagement/` (paste-able per
     client): `engagement.md` (client/scope/provided accounts/master
     attack flow w/ mermaid), `credentials.md` (creds table),
     `vulnerabilities/` (writeups w/ `GARB-001` garbage example +
     attachments; writeup frontmatter: severity/cvss/asset/status),
     `assets/` (1 subfolder per network; per-asset note = frontmatter
     network/os/services/phase + Nmap → Exploit → Privesc → Credential
     dump as a raw `text` block for pasted dumps).
     BOTH VIEW FILES SIT AT THE TEMPLATE ROOT next to
     engagement.md/creds.md: `assets.canvas` (assets as embedded notes
     grouped per network — STATIC nodes, unlike the old assets.base; when
     pasting, node paths must be updated / new assets need a node, a
     future cardgen could regenerate it) and `vulnerabilities.base`
     (severity table + severity Kanban, property-based filter
     `file.hasProperty("severity")` — travels with the paste, zero edits).
     TWEAK PENDING W/ USER: decide later if cardgen should auto-instantiate.
4. **User's own work, do not do in sessions**: bashrc `merge_checklist()`
   + `powershell_notes()` + p3ng0s-live loot sync cutover to ttp-db
   (harvest path becomes `ttp-db/ttp/`); optional 3-Host platform
   Kanban base.


## Playbooks area (`ttp/playbooks/<topic>/`)

Misc tool/mission checklists that aren't TTP material (old vault
`Checklists/` leftovers + one-offs like impacket). Same port rules as
`project/` (slugs, no sticker/color, fence rules, per-topic attachments)
— optional lowercase `type` kept when the source had one. NOTE: lives
under `ttp/` but **lint exempts it from TTP card rules** (no type/status
required); bash blocks still kept harvest-clean (no comments — the bashrc
cutover may sweep all of `ttp/`, keep that in mind when choosing the
harvest path).
- `ttp/playbooks/flipper-zero/` — DONE: flipper-build-guide, flipper-modules
  (video game + WiFi/Marauder), pwnagotchi, edit-universal-remotes-data
  (infrared), uart-terminal (gpio), mifare-classic (pacs),
  powershell-c2-implant-duckyscripts (usb); 21 attachments from
  `Checklists/res/`; typo fixes: Myfare→mifare, in-plant→implant.
- `ttp/playbooks.base` — GENERIC base (unlike section bases): filter
  `file.inFolder("ttp/playbooks")`, table (folder/name/type) + kanban
  grouped by `file.folder` (topic subfolders = columns).
  NOT ported from Black Team (user trimmed): Black Team.md cover,
  shopping list, remaining Documentation/References.

## Session workflow used so far (repeat per batch/section)

read sources → classify (template + type + platform + merges) → write cards
(stubs via script, content by hand) → extract embeds from written cards →
copy+rename source attachments → `gen_views.py <Section>` (TTP sections
only) → `lint.py` → fix violations → report with tables (counts, types,
statuses, trims, judgment calls) → user reviews → next batch.

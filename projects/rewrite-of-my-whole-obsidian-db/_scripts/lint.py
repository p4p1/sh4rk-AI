#!/usr/bin/env python3
"""Lint the ttp-db vault.
TTP card rules (slug naming, frontmatter keys, status values,
bash/powershell hygiene) apply to cards under ttp/ only.
Fence-tag correctness and embed resolution are enforced vault-wide.
Exit code 1 on any violation."""

import os, re, sys

VAULT = sys.argv[1] if len(sys.argv) > 1 else \
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTP_DIR = os.path.join(VAULT, "ttp")
PLAYBOOKS_DIR = os.path.join(TTP_DIR, "playbooks")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.md$")
FENCE = re.compile(r"^```([a-zA-Z0-9+#-]*)")
EMBED = re.compile(r"!\[\[([^\]|]+?)(\|[^\]]*)?\]\]")
ALLOWED_STATUS = {"Backlog", "Not started", "In progress", "Done"}
SKIP_DIRS = {".obsidian", ".trash", "_scripts"}

violations = []


def all_md_files():
    for dirpath, dirnames, filenames in os.walk(VAULT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".md") and not fn.startswith("_") and fn != "PROJECT.md":
                yield dirpath, fn


for dirpath, fn in all_md_files():
    path = os.path.join(dirpath, fn)
    rel = os.path.relpath(path, VAULT)
    is_ttp = (os.path.commonpath([os.path.abspath(path), TTP_DIR]) == TTP_DIR
              and os.path.commonpath([os.path.abspath(path), PLAYBOOKS_DIR]) != PLAYBOOKS_DIR)
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()

    if is_ttp:
        # 1. slug naming
        if not SLUG.match(fn):
            violations.append(f"{rel}: filename is not a lowercase kebab slug")

        # 2. frontmatter keys
        fm = re.match(r"^---\n(.*?)\n---", text, re.S)
        if not fm:
            violations.append(f"{rel}: missing frontmatter")
        else:
            keys = {l.split(":", 1)[0].strip() for l in fm.group(1).split("\n") if ":" in l}
            if "type" not in keys:
                violations.append(f"{rel}: frontmatter missing 'type'")
            if "status" not in keys:
                violations.append(f"{rel}: frontmatter missing 'status'")
            m = re.search(r"^status:\s*(.+)$", fm.group(1), re.M)
            if m and m.group(1).strip() not in ALLOWED_STATUS:
                violations.append(f"{rel}: bad status {m.group(1).strip()!r}")

    # 3/4. fenced blocks: tag presence/case (vault-wide),
    #      harvestable-block hygiene (ttp/ only)
    # %%-commented blocks (e.g. obsidian-kanban's settings) are plugin
    # serialization, not card content — fences inside them are skipped.
    lines = text.split("\n")
    in_block, tag, in_comment = False, "", False
    for i, line in enumerate(lines, 1):
        if not in_block and line.strip().startswith("%%"):
            in_comment = not in_comment
            continue
        if in_comment:
            continue
        m = FENCE.match(line)
        if not in_block and m:
            tag = m.group(1)
            if not tag:
                violations.append(f"{rel}:{i}: bare code fence (missing language tag)")
            elif tag != tag.lower():
                violations.append(f"{rel}:{i}: fence tag '{tag}' not lowercase")
            in_block = True
        elif in_block and line.strip() == "```":
            in_block, tag = False, ""
        elif in_block and is_ttp and tag in ("bash", "powershell"):
            s = line.strip()
            if s.startswith("#") or s.startswith("//"):
                violations.append(f"{rel}:{i}: comment inside {tag} block (pollutes shell harvest)")
            if s.endswith("\\"):
                violations.append(f"{rel}:{i}: line continuation inside {tag} block")
            if "<<" in line and not line.strip().startswith("echo"):
                violations.append(f"{rel}:{i}: heredoc inside {tag} block")

    # 5. embeds resolve to real files somewhere in the vault
    for name in EMBED.findall(text):
        name = name[0].strip()
        base = os.path.basename(name)
        hits = []
        for dp, dn, fns in os.walk(VAULT):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            if base in fns:
                hits.append(os.path.join(dp, base))
        if not hits:
            violations.append(f"{rel}: embedded file not found in vault: {base}")

if violations:
    print(f"{len(violations)} violation(s):")
    for v in violations:
        print(f"  - {v}")
    sys.exit(1)
print("lint: OK")

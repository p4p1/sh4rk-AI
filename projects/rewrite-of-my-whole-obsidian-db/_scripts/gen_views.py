#!/usr/bin/env python3
"""Generate cumulative section views:
  - <section>/_review.md : every card embedded in full, one scrollable page
  - <section>/<Section>.canvas : all cards as note embeds in per-type groups
  - <Section>.base : 2 views (file list table + type-grouped kanban,
    title-only, type-less files hidden from the kanban)
Usage: gen_views.py <section-name>   e.g. gen_views.py Wireless
"""

import json, os, re, sys

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTP = "ttp"  # section folders live under this subfolder
if len(sys.argv) < 2:
    sys.exit("usage: gen_views.py <section>")
SECTION = sys.argv[1]
SEC_DIR = os.path.join(VAULT, TTP, SECTION)
if not os.path.isdir(SEC_DIR):
    sys.exit(f"no such section: {SEC_DIR}")

TYPE_ORDER = ["setup", "discovery", "input", "login", "session", "uri",
              "recon", "initial-access", "exploitation", "privesc",
              "credential-access", "lateral-movement", "persistence",
              "defense-evasion", "exfiltration", "WPA/2", "WEP", "WPS", "EAP",
              "MITM", "rogue-AP", "cracking", "client-side", "logic", "api",
              "header", "tls", "error", "tool", "misc",
              # 5-Phones (OWASP-MASVS vocab, kept from source)
              "authentication", "code", "cryptography", "network",
              "platform", "privacy", "resilience", "storage", "bypass"]

def slug_of(fn):
    return fn[:-3]

cards = []
has_hw = has_plat = False
for fn in os.listdir(SEC_DIR):
    if not fn.endswith(".md") or fn.startswith("_"):
        continue
    with open(os.path.join(SEC_DIR, fn), encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    ctype, keys = "misc", set()
    if m:
        keys = {l.split(":", 1)[0].strip() for l in m.group(1).split("\n") if ":" in l}
        t = re.search(r"^type:\s*(.+)$", m.group(1), re.M)
        if t:
            ctype = t.group(1).strip()
    has_hw = has_hw or ("hardware" in keys and "type" in keys)
    has_plat = has_plat or ("platform" in keys and "type" in keys)
    cards.append({"slug": slug_of(fn), "type": ctype})

cards.sort(key=lambda c: (TYPE_ORDER.index(c["type"]) if c["type"] in TYPE_ORDER else 99, c["slug"]))

# ---- review note ----
review_path = os.path.join(SEC_DIR, "_review.md")
with open(review_path, "w", encoding="utf-8") as f:
    f.write(f"# {SECTION} — card review\n\n")
    f.write(f"Auto-generated. Every card embedded in full for a single-scroll review — regenerate with `_scripts/gen_views.py {SECTION}`.\n\n")
    for c in cards:
        f.write(f"---\n\n## {c['slug']}  `({c['type']})`\n\n")
        f.write(f"![[{c['slug']}]]\n\n")
print(f"review: {review_path} ({len(cards)} cards)")

# ---- canvas ----
NODE_W, NODE_H, GAP = 420, 320, 40
GROUP_HEADER, GROUP_GAP = 80, 80
PER_ROW = 3
GROUPS_PER_BAND = 3

groups = {}
for c in cards:
    groups.setdefault(c["type"], []).append(c)

nodes, x_cursor, y_cursor, band_max_h = [], 0, 0, 0
for gtype, gcards in sorted(groups.items(),
                            key=lambda kv: TYPE_ORDER.index(kv[0]) if kv[0] in TYPE_ORDER else 99):
    rows = max(1, (len(gcards) + PER_ROW - 1) // PER_ROW)
    g_w = PER_ROW * (NODE_W + GAP) - GAP
    g_h = GROUP_HEADER + rows * (NODE_H + GAP) - GAP
    nodes.append({"id": f"g-{gtype}", "type": "group", "x": x_cursor, "y": y_cursor,
                  "width": g_w, "height": g_h, "label": gtype})
    for i, c in enumerate(gcards):
        col, row = i % PER_ROW, i // PER_ROW
        nodes.append({"id": f"n-{c['slug']}", "type": "file",
                      "file": f"{TTP}/{SECTION}/{c['slug']}.md",
                      "x": x_cursor + col * (NODE_W + GAP),
                      "y": y_cursor + GROUP_HEADER + row * (NODE_H + GAP),
                      "width": NODE_W, "height": NODE_H})
    band_max_h = max(band_max_h, g_h)
    x_cursor += g_w + GROUP_GAP
    if (len(nodes) and sum(1 for n in nodes if n["type"] == "group") % GROUPS_PER_BAND == 0):
        x_cursor, y_cursor = 0, y_cursor + band_max_h + GROUP_GAP
        band_max_h = 0

canvas_path = os.path.join(VAULT, TTP, "canvas", f"{SECTION}.canvas")
with open(canvas_path, "w", encoding="utf-8") as f:
    json.dump({"nodes": nodes, "edges": []}, f, indent=1)
print(f"canvas: {canvas_path} ({len(nodes)} nodes)")

# ---- base (file list + title-only kanban grouped by type) ----
types_present = ([t for t in TYPE_ORDER if t in groups]
                 + sorted(t for t in groups if t not in TYPE_ORDER))
cols = ["file.name", "type", "status"]
if has_plat:
    cols.append("platform")
if has_hw:
    cols.append("hardware")

lines = [
    "filters:",
    "  and:",
    f'    - file.inFolder("{TTP}/{SECTION}")',
    "views:",
    "  - type: table",
    "    name: File list",
    "    filters:",
    "      and:",
    '        - \'!file.name.endsWith(".png")\'',
    '        - \'!file.name.endsWith(".jpg")\'',
    "    order:",
]
lines += [f"      - {c}" for c in cols]
lines += [
    "    sort:",
    "      - property: status",
    "        direction: ASC",
    "      - property: type",
    "        direction: ASC",
    "    limit: 100",
    "    columnSize:",
    "      file.name: 512",
    "  - type: kanban",
    "    name: Kanban",
    "    groupBy:",
    "      property: type",
    "      direction: ASC",
    "    groupOrder:",
]
lines += [f"      - {t}" for t in types_present]
lines += [
    "    order:",
    "      - file.name",
    "    filter:",
    "      and:",
    "        - type != null",
]
base_path = os.path.join(VAULT, TTP, "base", f"{SECTION}.base")
with open(base_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"base: {base_path} ({len(types_present)} type groups)")

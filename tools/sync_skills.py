#!/usr/bin/env python3
"""Sync the skill catalogs from skills/catalog.toml + skills/*/SKILL.md.

Source of truth: skills/catalog.toml — one block per skill:
  tagline      root README table text
  tagline_web  site card text (falls back to tagline)
  accent       site card color

Targets, from the repo root:
  README.md        the skills table row
  docs/index.html  the SKILLS array card

A skill folder missing from the catalog still gets wired: tagline derived
from its description head, accent auto-picked from the palette, and the
derived block appended to catalog.toml so the copy can be polished by
hand later. Folders are audited too: SKILL.md frontmatter needs a name
matching the folder and a description (opencode filters without one),
and every skill folder needs its own README.md rundown.

Sync never deletes — orphaned catalog/table/array entries are reported
for hand removal.

Usage:
  ./sync_skills.py             wire + update both catalogs
  ./sync_skills.py --check     audit only — exit 0 in sync, 1 on drift, 2 on errors
  ./sync_skills.py --root DIR  operate on another checkout (testing)
"""
import argparse
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PALETTE = ["#e8a87c", "#7fb58c", "#b58ce0", "#e0716b", "#8cd0c0",
           "#d4a537", "#6bb5d0", "#c98f5e"]
GITHUB_TREE = "https://github.com/p4p1/sh4rk-AI/tree/main/skills"


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    raw = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m and not line[:1].isspace():
            key = m.group(1)
            first = m.group(2).strip()
            raw[key] = [] if first in (">", ">-", "|", "|-") else [first]
        elif key is not None and line.strip():
            raw[key].append(line.strip())
    out = {}
    for k, parts in raw.items():
        value = " ".join(p for p in parts if p)
        if len(parts) == 1 and len(value) > 1 and value[0] == value[-1] == '"':
            value = value[1:-1]
        out[k] = value
    return out


def derive_tagline(fm):
    desc = fm.get("description", "")
    cuts = [desc.find(c) for c in (".", " — ", ": ") if desc.find(c) != -1]
    cut = min(cuts) if cuts else len(desc)
    head = desc[:cut].strip().rstrip(".")
    return head if len(head) >= 10 else desc


def toml_quote(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def load_skills(skills_dir):
    skills = []
    for d in sorted(skills_dir.iterdir()):
        if not d.is_dir():
            continue
        entry = {"dir": d, "name": d.name, "errors": [], "warnings": []}
        skill_md = d / "SKILL.md"
        if not skill_md.is_file():
            entry["errors"].append("no SKILL.md")
            skills.append(entry)
            continue
        fm = parse_frontmatter(skill_md.read_text())
        if fm is None:
            entry["errors"].append("SKILL.md frontmatter unparseable (missing --- block?)")
            skills.append(entry)
            continue
        if fm.get("name") != d.name:
            entry["errors"].append(f"frontmatter name {fm.get('name')!r} != folder {d.name!r}")
        if not fm.get("description"):
            entry["errors"].append("missing description — opencode filters skills without one")
        if not (d / "README.md").is_file():
            entry["warnings"].append("skills/" + d.name + "/ has no README.md rundown")
        entry["fm"] = fm
        skills.append(entry)
    return skills


def build_plan(skills, catalog):
    plan = []
    for s in skills:
        name = s["name"]
        item = dict(s)
        cat = catalog.get(name, {})
        item["catalog_missing"] = name not in catalog
        item["tagline"] = cat.get("tagline") or derive_tagline(s.get("fm", {}))
        item["tagline_web"] = cat.get("tagline_web") or item["tagline"]
        item["accent"] = cat.get("accent") or ""
        plan.append(item)
    used = {item["accent"].lower() for item in plan if item["accent"]}
    for item in plan:
        if not item["accent"]:
            free = [c for c in PALETTE if c not in used]
            if not free:
                item["errors"].append("palette exhausted — set an accent in skills/catalog.toml")
                continue
            item["accent"] = free[0]
            used.add(free[0])
    return plan


def read_catalog(path):
    if not path.is_file():
        return {}
    return tomllib.loads(path.read_text())


def append_catalog_block(path, item):
    block = "\n[" + item["name"] + "]\n"
    if item.get("catalog_missing"):
        block = "\n# derived by sync_skills.py — polish this copy by hand\n[" + item["name"] + "]\n"
    block += "tagline = " + toml_quote(item["tagline"]) + "\n"
    if item["tagline_web"] != item["tagline"]:
        block += "tagline_web = " + toml_quote(item["tagline_web"]) + "\n"
    block += "accent = " + toml_quote(item["accent"]) + "\n"
    with path.open("a") as f:
        f.write(block)


def readme_row(name, tagline):
    safe = tagline.replace("|", "\\|")
    return "| [`skills/" + name + "`](skills/" + name + "/) | " + safe + " |"


def sync_readme(text, plan):
    lines = text.splitlines()
    head = None
    for i, line in enumerate(lines):
        if line.strip() == "| Skill | What it is |":
            head = i
            break
    if head is None:
        return None, None, "skills table (| Skill | What it is |) not found in README.md"
    i = head + 1
    while i < len(lines) and re.match(r"^\|\s*:?-+", lines[i]):
        i += 1
    first = i
    while i < len(lines) and lines[i].startswith("| ["):
        i += 1
    last = i
    actions = []
    ok = [p for p in plan if not p["errors"]]
    for item in ok:
        name = item["name"]
        want = readme_row(name, item["tagline"])
        found = None
        for r in range(first, last):
            m = re.match(r"^\|\s*\[`skills/([A-Za-z0-9_-]+)`\]", lines[r])
            if m and m.group(1) == name:
                found = r
                break
        if found is None:
            lines.insert(last, want)
            last += 1
            actions.append("wired " + name + " into the README table")
        elif lines[found] != want:
            lines[found] = want
            actions.append("updated README row for " + name)
    for r in range(first, last):
        m = re.match(r"^\|\s*\[`skills/([A-Za-z0-9_-]+)`\]", lines[r])
        if m and not (ROOTED / "skills" / m.group(1)).is_dir():
            actions.append("orphan README row: " + m.group(1) + " (sync never deletes — remove by hand)")
    new = "\n".join(lines) + "\n" if lines else ""
    return new, actions, None


def site_entry_lines(name, tagline_web, accent):
    one = tagline_web.replace('"', '\\"')
    return [
        "  {",
        '    title: "' + name + '",',
        '    one: "' + one + '",',
        '    url: "' + GITHUB_TREE + "/" + name + '",',
        '    accent: "' + accent + '",',
        "  },",
    ]


def sync_site(text, plan):
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip() == "const SKILLS = [":
            start = i
            break
    if start is None:
        return None, None, "SKILLS array not found in docs/index.html"
    end = None
    for i in range(start + 1, len(lines)):
        if lines[i].rstrip() == "];":
            end = i
            break
    if end is None:
        return None, None, "SKILLS array has no closing ]; in docs/index.html"
    entries = {}
    cur = None
    for i in range(start + 1, end):
        s = lines[i].strip()
        if s == "{":
            cur = i
        elif s in ("},", "}") and cur is not None:
            m = re.search(r'title:\s*"([^"]*)"', "\n".join(lines[cur:i + 1]))
            if m:
                entries[m.group(1)] = (cur, i)
            cur = None
    actions = []
    ok = [p for p in plan if not p["errors"]]
    replacements = []
    fresh = []
    for item in ok:
        name = item["name"]
        want = site_entry_lines(name, item["tagline_web"], item["accent"])
        if name in entries:
            a, b = entries[name]
            if lines[a:b + 1] != want:
                replacements.append((a, b, want, name))
        else:
            fresh.append((want, name, item["accent"]))
    for a, b, want, name in sorted(replacements, reverse=True):
        lines[a:b + 1] = want
        actions.append("updated site card for " + name)
    end = None
    for i in range(len(lines) - 1, 0, -1):
        if lines[i].rstrip() == "];" and i > start:
            end = i
            break
    for want, name, accent in fresh:
        lines[end:end] = want
        end += len(want)
        actions.append("wired " + name + " into the site SKILLS array (accent " + accent + ")")
    for name in entries:
        if not (ROOTED / "skills" / name).is_dir():
            actions.append("orphan site card: " + name + " (sync never deletes — remove by hand)")
    new = "\n".join(lines) + "\n" if lines else ""
    return new, actions, None


ROOTED = REPO


def main():
    global ROOTED
    ap = argparse.ArgumentParser(description="sync skill catalogs (README table + site SKILLS array)")
    ap.add_argument("--check", action="store_true", help="audit only — no writes, exit 1 on drift")
    ap.add_argument("--root", default=str(REPO), help="repo root to operate on (default: this checkout)")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    ROOTED = root

    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        print("no skills/ folder under " + str(root), file=sys.stderr)
        return 2
    readme = root / "README.md"
    site = root / "docs" / "index.html"
    catalog_path = skills_dir / "catalog.toml"
    if not readme.is_file() or not site.is_file():
        print("README.md or docs/index.html missing under " + str(root), file=sys.stderr)
        return 2

    catalog = read_catalog(catalog_path)
    skills = load_skills(skills_dir)
    plan = build_plan(skills, catalog)

    hard = []
    for item in plan:
        for e in item["errors"]:
            hard.append("skills/" + item["name"] + ": " + e)
    for name in catalog:
        if not (skills_dir / name).is_dir():
            hard.append("skills/catalog.toml lists '" + name + "' but there is no such folder")

    readme_new, r_actions, r_err = sync_readme(readme.read_text(), plan)
    site_new, s_actions, s_err = sync_site(site.read_text(), plan)
    for err in (r_err, s_err):
        if err:
            hard.append(err)
    if hard:
        for h in hard:
            print("error: " + h, file=sys.stderr)
        return 2

    actions = []
    if args.check:
        actions = r_actions + s_actions
    else:
        actions = list(r_actions)
        derived = [p for p in plan if p.get("catalog_missing") and not p["errors"]]
        if readme_new != readme.read_text():
            readme.write_text(readme_new)
        if site_new != site.read_text():
            site.write_text(site_new)
        for item in derived:
            append_catalog_block(catalog_path, item)
            actions.append("added [" + item["name"] + "] block to skills/catalog.toml (derived — polish the copy by hand)")
        actions += s_actions
    for item in plan:
        for w in item["warnings"]:
            actions.append("warn: " + w)

    drift = [a for a in actions if not a.startswith("warn:")]
    for a in actions:
        print(a)
    if not drift and not [a for a in actions if a.startswith("warn:")]:
        print("all " + str(len(plan)) + " skills in sync — nothing to do")
    if args.check:
        return 1 if drift else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

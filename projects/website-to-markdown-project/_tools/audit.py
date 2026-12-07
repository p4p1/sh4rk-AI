#!/usr/bin/env python3
"""Audit blog posts for extraction risks before/after conversion.

Checks every blog/*.html post for:
  - unparseable / incomplete dates
  - code blocks with uncertain language detection
  - image/video references that don't exist on disk
  - post name vs image dir naming mismatches
  - leftover template placeholders

Usage:
  python3 _tools/audit.py                 # all posts
  python3 _tools/audit.py blog/foo.html   # specific files
Outputs a human-readable report to stdout and _tools/audit-report.csv.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mdconvert import parse_post, asset_refs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
IMG_ROOT = BLOG / "img"
CSV_OUT = Path(__file__).resolve().parent / "audit-report.csv"
TEMPLATE_FILES = {"post-1", "index"}


def post_image_refs(html: str) -> list[str]:
    return asset_refs(html)


def audit_post(path: Path) -> list[tuple[str, str]]:
    """Return list of (check, detail) flags for one post."""
    flags: list[tuple[str, str]] = []
    html = path.read_text(encoding="utf-8")
    post = parse_post(path)

    name = post.name
    if post.date is None:
        flags.append(("date", "unparseable or incomplete date"))
    if "TIMESTAMP" in html or "TITLE</h1>" in html:
        flags.append(("template", "contains template placeholders"))

    # asset references: verify each img/... src exists
    for ref in post_image_refs(html):
        if ref.startswith("img/"):
            target = BLOG / ref
            if not target.exists():
                flags.append(("asset", f"missing local asset: {ref}"))
    # videos
    for vid in re.findall(r'<video[^>]*src="([^"]+)"', html):
        if not (BLOG / vid).exists():
            flags.append(("asset", f"missing video: {vid}"))

    # dir naming mismatch: which img/ subdir does this post reference?
    dirs = {ref.split("/")[1] for ref in post_image_refs(html) if ref.startswith("img/")}
    for d in sorted(dirs):
        flags.append(("img-dir", f"uses img/{d}/"))

    # language uncertainty is reported via post.issues already
    for issue in post.issues:
        if "uncertain" in issue:
            flags.append(("code-lang", issue.split(": ", 1)[-1]))
        else:
            flags.append(("extract", issue.split(": ", 1)[-1]))
    return flags


def find_orphans() -> list[str]:
    """Orphans must be computed against ALL posts, not the audited subset."""
    used: set[str] = set()
    for html_path in BLOG.glob("*.html"):
        for ref in post_image_refs(html_path.read_text(encoding="utf-8")):
            if ref.startswith("img/"):
                used.add(ref.split("/")[1])
    return sorted(d.name for d in IMG_ROOT.iterdir()
                  if d.is_dir() and d.name not in used)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="specific files (default: all posts)")
    args = ap.parse_args()

    if args.files:
        posts = [Path(f) for f in args.files]
    else:
        posts = sorted(p for p in BLOG.glob("*.html") if p.stem not in TEMPLATE_FILES)

    all_flags: dict[str, list[tuple[str, str]]] = {}
    for path in posts:
        flags = audit_post(path)
        if flags:
            all_flags[path.stem] = flags

    # ---- report ----
    print(f"Audited {len(posts)} post(s), {len(all_flags)} with flags:\n")
    for name, flags in all_flags.items():
        print(f"## {name}")
        for check, detail in flags:
            print(f"  [{check}] {detail}")
        print()

    orphans = find_orphans()
    if orphans:
        print("## Orphan image dirs (no post references them): " + ", ".join(orphans) + "\n")

    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["post", "check", "detail"])
        for name, flags in all_flags.items():
            for check, detail in flags:
                writer.writerow([name, check, detail])
    print(f"CSV report written to {CSV_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

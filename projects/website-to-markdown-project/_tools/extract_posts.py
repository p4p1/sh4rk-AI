#!/usr/bin/env python3
"""Batch-convert blog HTML posts to Obsidian markdown.

Usage:
  python3 _tools/extract_posts.py blog/post-name.html [more.html ...]
  python3 _tools/extract_posts.py --all
  python3 _tools/extract_posts.py blog/post-name.html --dry-run

Outputs:
  blog-md/<post-name>.md       converted post (frontmatter + body)
  blog-md/img/<dir>/           asset dirs referenced by the post, copied
                               verbatim from blog/img/ (index.html skipped)
  sidebar.json                 sidebar cards per post (merged, repo root)
  _tools/extract-issues.json   issues flagged during extraction
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mdconvert import (parse_post, rss_descriptions, asset_refs,  # noqa: E402
                       referenced_img_dirs)

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
BLOG_MD = ROOT / "blog-md"
SIDEBAR_JSON = ROOT / "sidebar.json"
ISSUES_JSON = Path(__file__).resolve().parent / "extract-issues.json"
RSS = ROOT / "rss" / "blog.xml"

TEMPLATE_FILES = {"post-1", "index"}


def iter_posts(paths: list[str] | None, all_posts: bool) -> list[Path]:
    if all_posts:
        return sorted(p for p in BLOG.glob("*.html") if p.stem not in TEMPLATE_FILES)
    return [Path(p) for p in (paths or [])]


def load_sidebar() -> dict:
    if SIDEBAR_JSON.exists():
        return json.loads(SIDEBAR_JSON.read_text(encoding="utf-8"))
    return {}


def sync_assets(html: str, post_name: str) -> list[str]:
    """Sync every local asset the post references into blog-md/.

    - img/<dir>/  -> blog-md/img/<dir>/  (whole dir, minus index.html)
    - /assets/x   -> blog-md/assets/x    (individual referenced files)
    Returns the list of copied dir/file descriptions.
    """
    copied: list[str] = []
    for img_dir in sorted(referenced_img_dirs(html)):
        src_dir = BLOG / "img" / img_dir
        dst_dir = BLOG_MD / "img" / img_dir
        if not src_dir.is_dir():
            print(f"  WARN: referenced img dir img/{img_dir}/ does not exist",
                  file=sys.stderr)
            continue
        dst_dir.mkdir(parents=True, exist_ok=True)
        for f in src_dir.iterdir():
            if not f.is_file() or f.name == "index.html":
                continue
            shutil.copy2(f, dst_dir / f.name)
        copied.append(f"img/{img_dir}/")
    for ref in sorted(set(asset_refs(html))):
        if not ref.startswith("/assets/"):
            continue
        src = ROOT / ref.lstrip("/")
        if not src.is_file():
            print(f"  WARN: referenced asset {ref} does not exist", file=sys.stderr)
            continue
        dst = BLOG_MD / ref.lstrip("/")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(ref)
    return copied


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="HTML files to convert")
    ap.add_argument("--all", action="store_true", help="convert every post")
    ap.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    ap.add_argument("--no-assets", action="store_true",
                    help="skip copying img/ asset dirs into blog-md/")
    args = ap.parse_args()

    if not args.all and not args.files:
        ap.error("give files or --all")

    posts = iter_posts(args.files, args.all)
    if not posts:
        print("no posts to convert", file=sys.stderr)
        return 1

    descriptions = rss_descriptions(RSS) if RSS.exists() else {}
    sidebar = load_sidebar()
    issues: dict[str, list[str]] = {}
    converted = 0

    for path in posts:
        if path.stem in TEMPLATE_FILES:
            continue
        post = parse_post(path, description=descriptions.get(path.name))
        if post.issues:
            issues[post.name] = post.issues
        out = BLOG_MD / f"{post.name}.md"

        print(f"{path.name}: title={post.title!r} date={post.date} "
              f"sidebar_cards={len(post.sidebar)}")
        for issue in post.issues:
            print(f"  ISSUE: {issue}")
        if args.dry_run:
            continue

        BLOG_MD.mkdir(exist_ok=True)
        out.write_text(post.to_markdown() + "\n", encoding="utf-8")
        html = path.read_text(encoding="utf-8")
        if not args.no_assets:
            copied = sync_assets(html, post.name)
            if copied:
                print("  assets: copied " + ", ".join(copied))
        if post.sidebar:
            sidebar[post.name] = {"cards": post.sidebar}
        elif post.name in sidebar:
            del sidebar[post.name]  # post has no custom sidebar content
        converted += 1

    if args.dry_run:
        return 0

    SIDEBAR_JSON.write_text(json.dumps(sidebar, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8")
    ISSUES_JSON.write_text(json.dumps(issues, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
    print(f"\nconverted {converted} post(s); sidebar.json entries: {len(sidebar)}")
    if issues:
        print(f"flagged issues on {len(issues)} post(s) -> {ISSUES_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

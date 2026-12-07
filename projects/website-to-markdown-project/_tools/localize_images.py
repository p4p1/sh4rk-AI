#!/usr/bin/env python3
"""Rip externally-hosted images/banners into blog-md/img/<post>/ and patch the .md refs.

- Banner (first body image) -> img/<postname>/banner.<ext>
- Other body images -> img/<postname>/<original-basename>
- sidebar.json is NOT touched; fenced code blocks are skipped.
- Failed downloads are left external and reported.

Usage:
  python3 _tools/localize_images.py            # run
  python3 _tools/localize_images.py --dry-run # report only
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG_MD = ROOT / "blog-md"
MANIFEST = Path(__file__).resolve().parent / "localize-manifest.json"

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

MD_IMG = re.compile(r"(!\[[^\]]*\]\()(https?://[^)\s]+)(\))")
HTML_IMG = re.compile(r'(<img\s[^>]*src=")(https?://[^"]+)(")')
DDG_PROXY = re.compile(r"https?://external-content\.duckduckgo\.com/iu/\?u=([^&]+)")


def is_image(data: bytes, name: str) -> bool:
    if data.startswith(b"\x89PNG\r\n"):
        return True
    if data.startswith((b"GIF87a", b"GIF89a")):
        return True
    if data.startswith(b"\xff\xd8\xff"):
        return True
    if name.endswith(".svg") and (b"<svg" in data[:2000] or b"<?xml" in data[:2000]):
        return True
    if data.startswith(b"RIFF") and b"WEBP" in data[:16]:
        return True
    return False


def desired_name(url: str, is_banner: bool, seen: set[str]) -> tuple[str, str] | None:
    """Return (filename, extension) or None if not a rip-able image."""
    m = DDG_PROXY.search(url)
    inner = urllib.parse.unquote(m.group(1)) if m else url
    path = urllib.parse.urlsplit(inner).path
    base = path.rsplit("/", 1)[-1]
    ext = base.rsplit(".", 1)[-1].lower() if "." in base else ""
    if ext not in ("png", "jpg", "jpeg", "gif", "svg", "webp", "ico", "bmp"):
        m2 = re.search(r"\.(png|jpe?g|gif|svg|webp|ico|bmp)(?:$|[?#])", url, re.I)
        ext = m2.group(1).lower() if m2 else ""
    if not ext:
        return None
    if is_banner:
        fname = f"banner.{ext}"
    else:
        base = re.sub(r"[^A-Za-z0-9._-]", "_", base)[:80]
        if not base or base.startswith("."):
            base = f"image.{ext}"
        fname = base
    n = 1
    while fname in seen:
        fname = f"{fname.rsplit('.', 1)[0]}_{n}.{ext}"
        n += 1
    return fname, ext


def fetch(url: str, dest: Path) -> bool:
    tmp = dest.with_suffix(dest.suffix + ".part")
    r = subprocess.run(
        ["curl", "-sSL", "--fail", "--max-time", "30", "--retry", "2", "-A", UA,
         "-o", str(tmp), url],
        capture_output=True,
    )
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size < 100:
        tmp.unlink(missing_ok=True)
        return False
    data = tmp.read_bytes()
    if not is_image(data, dest.name):
        tmp.unlink(missing_ok=True)
        return False
    tmp.rename(dest)
    return True


def localize(post: Path, dry: bool) -> list[dict]:
    name = post.stem
    lines = post.read_text(encoding="utf-8").split("\n")
    manifest: list[dict] = []
    seen: set[str] = set()

    # banner = first image in the body (local or external)
    banner_idx, in_code = -1, False
    for i, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if MD_IMG.search(line) or HTML_IMG.search(line) or \
           re.search(r"!\[[^\]]*\]\(img/[^)]+\)", line) or \
           re.search(r'<img\s[^>]*src="img/', line):
            banner_idx = i
            break

    in_code = False
    for idx, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        is_banner = idx == banner_idx
        for pat, gidx in ((MD_IMG, 2), (HTML_IMG, 2)):
            m = pat.search(line)
            if not m:
                continue
            url = m.group(gidx)
            res = desired_name(url, is_banner, seen)
            if res is None:
                manifest.append({"url": url, "local": None, "status": "skipped (unknown type)"})
                continue
            fname, _ = res
            seen.add(fname)
            dest = BLOG_MD / "img" / name / fname
            local_ref = f"img/{name}/{fname}"
            if dest.exists() and dest.stat().st_size > 0:
                status = "already local"
                ok = True
            elif dry:
                manifest.append({"url": url, "local": local_ref, "status": "would fetch"})
                continue
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                ok = fetch(url, dest)
                status = "ripped" if ok else "FETCH FAILED - left external"
            if ok:
                new_line = pat.sub(lambda mm: mm.group(1) + local_ref + mm.group(3), line, count=1)
                lines[idx] = new_line
            manifest.append({"url": url, "local": local_ref if ok else None, "status": status})
            break  # one image per line

    if not dry:
        post.write_text("\n".join(lines), encoding="utf-8")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    all_manifests: dict[str, list[dict]] = {}
    failed = 0
    for post in sorted(BLOG_MD.glob("*.md")):
        m = localize(post, args.dry_run)
        if m:
            all_manifests[post.stem] = m
            for e in m:
                print(f"{post.stem}: {e['status']:32s} {e['url'][:70]}"
                      + (f"  -> {e['local']}" if e.get("local") else ""))
                if "FAILED" in e["status"]:
                    failed += 1

    if not args.dry_run:
        # merge with previous runs so the manifest stays cumulative
        prev = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
        for post, entries in all_manifests.items():
            known = {e["url"] for e in prev.get(post, [])}
            prev.setdefault(post, []).extend(e for e in entries if e["url"] not in known)
        MANIFEST.write_text(json.dumps(prev, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8")
        print(f"\nmanifest -> {MANIFEST}")
    print(f"{failed} fetch failure(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Live-check every externally-hosted URL used by the blog posts.

Sources: blog-md/*.md bodies (links, image embeds, placeholders) and
sidebar.json cards. Fenced code blocks are skipped (example content).
Output: _tools/url-report.md + _tools/url-report.csv

Usage: python3 _tools/url_report.py [--timeout 20] [--workers 10]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG_MD = ROOT / "blog-md"
SIDEBAR = ROOT / "sidebar.json"
OUT_MD = Path(__file__).resolve().parent / "url-report.md"
OUT_CSV = Path(__file__).resolve().parent / "url-report.csv"

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

SKIP = re.compile(
    r"fonts\.googleapis|googletagmanager|code-prettify|cdn\.jsdelivr|"
    r"redbubble\.com/people/p4piiii|github\.com/sponsors/p4p1|"
    r"^(https?://)?(10\.|127\.|localhost|x\.x\.x|domain\.name|164\.90\.)|"
    r"\$\{username\}|\{USERNAME\}|\{SET_USERNAME"
)
# external refs intentionally dropped during conversion (broken by design)
DROPPED_BY_DESIGN = {
    "https://drive.google.com/file/d/17_V8oOHD1WEFaSlDdO0M6rbQHQ0T84n7/view?usp=sharing":
        "wreath-report sidebar 'The Team' card (Cipher007's report)",
    "https://leosmith.wtf/freelance/":
        "7 posts' 'Book a phishing campaign' sidebar card CTA",
}
MANIFEST = Path(__file__).resolve().parent / "localize-manifest.json"


def collect() -> dict[str, dict[str, set]]:
    """url -> {location -> posts}"""
    urls: dict[str, dict[str, set]] = {}

    def add(url: str, post: str, loc: str):
        if url.endswith(('.', ',', ';', ')')):
            url = url.rstrip('.,;)')
        urls.setdefault(url, {}).setdefault(loc, set()).add(post)

    for p in sorted(BLOG_MD.glob("*.md")):
        post = p.stem
        in_code = False
        for n, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            loc = "banner" if n <= 12 and line.startswith("![") else "body"
            for u in re.findall(r"https?://[^\s\)\]\"'<>]+", line):
                add(u, post, loc)

    if SIDEBAR.exists():
        for post, data in json.loads(SIDEBAR.read_text(encoding="utf-8")).items():
            for card in data.get("cards", []):
                if card.get("image", "").startswith("http"):
                    add(card["image"], post, "sidebar-image")
                for link in card.get("links", []):
                    if link["url"].startswith("http"):
                        add(link["url"], post, "sidebar")
                for u in re.findall(r"https?://[^\s'\"<>]+", card.get("html", "")):
                    add(u, post, "sidebar-embed")
    return urls


def check(url: str, timeout: int) -> dict:
    r = subprocess.run(
        ["curl", "-sS", "-L", "-o", "/dev/null", "--max-time", str(timeout),
         "-A", UA, "-w", "%{http_code}\t%{url_effective}", url],
        capture_output=True, text=True,
    )
    out = r.stdout.strip().split("\t")
    code = int(out[0]) if out and out[0].isdigit() else 0
    final = out[1] if len(out) > 1 else url
    if code == 0:
        status = "dead (unreachable/timeout)"
    elif code >= 400:
        status = f"dead ({code})"
    elif final.rstrip("/") != url.rstrip("/"):
        status = f"redirect -> {final}"
    else:
        status = "ok"
    return {"url": url, "status": status, "code": code, "final": final}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()

    urls = collect()
    checkable = {u: locs for u, locs in urls.items() if not SKIP.search(u)}
    dropped = {u: locs for u, locs in urls.items() if SKIP.search(u)}

    todo = list(checkable) + [u for u in DROPPED_BY_DESIGN if u not in checkable]
    with ThreadPoolExecutor(args.workers) as ex:
        results = dict(zip(todo, ex.map(lambda u: check(u, args.timeout), todo)))

    # second pass: rate-limited / bot-blocked results get a sequential retry
    # with a delay; persistent anti-bot blocks are presumed alive, not dead
    import time
    blocked_re = re.compile(r"\((403|429|999)\)|unreachable/timeout")
    for url in todo:
        if blocked_re.search(results[url]["status"]):
            time.sleep(2)
            retry = check(url, args.timeout)
            if retry["status"] == "ok" or retry["status"].startswith("redirect"):
                results[url] = retry
            elif blocked_re.search(retry["status"]):
                code = retry["code"] or "unreachable"
                results[url] = {**retry,
                                "status": f"blocked ({code}, anti-bot - presumed alive)"}
            else:
                results[url] = retry

    rows = []
    for url, res in results.items():
        locs = checkable.get(url, {})
        posts = sorted(set().union(*locs.values())) if locs else []
        loc = ",".join(sorted(locs)) or "dropped-by-design"
        rows.append({
            "url": url, "status": res["status"], "http_code": res["code"],
            "final_url": res["final"], "locations": loc, "posts": ", ".join(posts),
            "note": DROPPED_BY_DESIGN.get(url, ""),
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    localized, rip_failed = [], []
    if MANIFEST.exists():
        for post, entries in json.loads(MANIFEST.read_text(encoding="utf-8")).items():
            for e in entries:
                if e.get("local"):
                    localized.append((post, e["url"], e["local"]))
                elif "FAILED" in e["status"]:
                    rip_failed.append((post, e["url"]))

    dead = [r for r in rows if r["status"].startswith("dead")]
    blocked = [r for r in rows if r["status"].startswith("blocked")]
    redir = [r for r in rows if r["status"].startswith("redirect")]
    ok = [r for r in rows if r["status"] == "ok"]

    with open(OUT_MD, "w", encoding="utf-8") as f:
        w = f.write
        w("# Blog external URL report\n\n")
        w(f"Checked {len(rows)} URLs: **{len(dead)} dead**, {len(blocked)} blocked "
          f"(anti-bot, presumed alive), {len(redir)} redirect, {len(ok)} ok. "
          f"Plus {len(localized)} images already localized "
          f"(see _tools/localize-manifest.json) and {len(dropped)} skipped as "
          f"chrome/placeholders.\n\n")
        w("## Dead\n\n| url | location | posts |\n|---|---|---|\n")
        for r in sorted(dead, key=lambda r: r["url"]):
            w(f"| {r['url']} | {r['locations']} | {r['posts']} {r['note']} |\n")
        w("\n## Blocked (anti-bot, presumed alive)\n\n")
        for r in sorted(blocked, key=lambda r: r["url"]):
            w(f"- {r['url']}  {r['status']}  ({r['locations']}) {r['posts']}\n")
        w("\n## Redirects\n\n| url | status | posts |\n|---|---|---|\n")
        for r in sorted(redir, key=lambda r: r["url"]):
            w(f"| {r['url']} | {r['status']} | {r['posts']} |\n")
        w("\n## OK\n\n")
        for r in sorted(ok, key=lambda r: r["url"]):
            w(f"- {r['url']}  ({r['locations']}) {r['posts']}\n")
        w("\n## Localized images (no longer external)\n\n")
        for post, url, local in localized:
            w(f"- {local}  <- {url[:90]}  ({post})\n")
        w("\n### Rip failures (dead originals, left external)\n\n")
        for post, url in rip_failed:
            w(f"- {url}  ({post})\n")

    print(f"{len(rows)} checked: {len(dead)} dead, {len(redir)} redirect, {len(ok)} ok")
    print(f"report -> {OUT_MD}")
    for r in sorted(dead, key=lambda r: r["url"]):
        print(f"  DEAD {r['status']:20s} {r['url'][:90]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

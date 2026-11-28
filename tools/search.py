#!/usr/bin/env python3
"""Web search that survives bot-walls (companion tool for opencode sessions).

Why this exists: webfetch + plain curl get captcha'd by DuckDuckGo, Mojeek,
SearXNG etc. after a few automated queries. A real browser (Playwright
Chromium) passes most walls, and YouTube search works straight through
with consent cookies preloaded.

Usage:
  ./search.py yt   'query' ['query2' ...]   # YouTube: title + watch URL
  ./search.py ddg  'query' ...             # DuckDuckGo (3 endpoints, in order)
  ./search.py bing 'query' ...             # Bing (decodes bing /ck/ redirects)
  ./search.py g    'query' ...             # Google (EU consent handled)
  ./search.py all  'query' ...             # all engines, per query

Output: one '### query' block per query, then 'title<TAB>url' rows.

Setup (one-time):
  pip install playwright && python3 -m playwright install chromium
"""
import base64
import sys
import urllib.parse
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
YT_CONSENT = [
    {"name": "CONSENT", "value": "YES+cb.20210328-17-p0.en+FX+419", "domain": ".youtube.com", "path": "/"},
    {"name": "SOCS", "value": "CAI", "domain": ".youtube.com", "path": "/"},
]


def dump(label, rows):
    print(f"### {label}")
    if not rows:
        print("  (no results)")
    for text, url in rows:
        print(f"  {text}\t{url}")


def harvest(page, selector, cap=10):
    rows, seen = [], set()
    for a in page.query_selector_all(selector)[:40]:
        href = a.get_attribute("href") or ""
        text = (a.inner_text() or "").strip().replace("\t", " ")
        if href.startswith("http") and len(text) > 3 and href not in seen:
            seen.add(href)
            rows.append((text, href))
        if len(rows) >= cap:
            break
    return rows


def yt(page, query, cap=10):
    page.context.add_cookies(YT_CONSENT)
    page.goto("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query), timeout=45000)
    try:
        page.wait_for_selector("ytd-video-renderer", timeout=15000)
    except Exception:
        page.wait_for_timeout(4000)  # grid layout / consent variants: wait it out
    rows, seen = [], set()
    for a in page.query_selector_all("ytd-video-renderer a#video-title, ytd-rich-item-renderer a#video-title")[:20]:
        href = a.get_attribute("href") or ""
        text = (a.get_attribute("title") or "").strip().replace("\t", " ")
        if "watch?v=" in href and href not in seen:
            seen.add(href)
            vid = href.split("watch?v=")[1].split("&")[0]
            rows.append((text, f"https://www.youtube.com/watch?v={vid}"))
        if len(rows) >= cap:
            break
    return rows


def ddg(page, query):
    q = urllib.parse.quote_plus(query)
    for url in (
        "https://html.duckduckgo.com/html/?q=" + q,
        "https://lite.duckduckgo.com/lite/?q=" + q,
        "https://duckduckgo.com/?q=" + q,
    ):
        try:
            page.goto(url, timeout=45000)
            page.wait_for_timeout(3000)
            rows = harvest(page, "a.result__a") or harvest(page, "a")
            if rows:
                return rows
        except Exception:
            continue
    return []


def unbing(href):
    if "/ck/" in href and "u=" in href:
        try:
            u = urllib.parse.parse_qs(href.split("?", 1)[1])["u"][0]
            if u.startswith("a1"):
                pad = "=" * (-len(u[2:]) % 4)
                return base64.b64decode(u[2:] + pad).decode()
        except Exception:
            pass
    return href


def bing(page, query):
    page.goto("https://www.bing.com/search?q=" + urllib.parse.quote_plus(query), timeout=45000)
    page.wait_for_timeout(3000)
    rows, seen = [], set()
    for a in page.query_selector_all("li.b_algo h2 a")[:10]:
        href = unbing(a.get_attribute("href") or "")
        text = (a.inner_text() or "").strip().replace("\t", " ")
        if href.startswith("http") and href not in seen:
            seen.add(href)
            rows.append((text, href))
    return rows


def google(page, query):
    page.goto("https://www.google.com/search?q=" + urllib.parse.quote_plus(query) + "&num=10", timeout=45000)
    for sel in ("button:has-text('Accept all')", "#L2AGLb", "#W0wltc"):
        try:
            page.click(sel, timeout=2500)
            page.wait_for_timeout(2500)
            break
        except Exception:
            continue
    page.wait_for_timeout(2500)
    rows, seen = [], set()
    for h3 in page.query_selector_all("a h3")[:40]:
        href = h3.evaluate("e => e.closest('a') ? e.closest('a').href : ''")
        text = (h3.inner_text() or "").strip().replace("\t", " ")
        if href.startswith("http") and "google." not in urllib.parse.urlparse(href).netloc and href not in seen:
            seen.add(href)
            rows.append((text, href))
        if len(rows) >= 10:
            break
    return rows


ENGINES = {"yt": yt, "ddg": ddg, "bing": bing, "g": google}
ALL = [yt, ddg, bing, google]


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in (*ENGINES, "all"):
        print(__doc__)
        return 1
    mode, queries = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=UA, locale="en-US", viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        for q in queries:
            if mode == "all":
                for fn in ALL:
                    try:
                        dump(f"[{fn.__name__}] {q}", fn(page, q))
                    except Exception as e:
                        dump(f"[{fn.__name__}] {q} ERROR", [[str(e)[:150], ""]])
            else:
                try:
                    dump(q, ENGINES[mode](page, q))
                except Exception as e:
                    dump(q + " ERROR", [[str(e)[:150], ""]])
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
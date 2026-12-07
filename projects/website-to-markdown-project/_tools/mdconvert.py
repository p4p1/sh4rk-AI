#!/usr/bin/env python3
"""Shared library for the blog HTML -> Obsidian markdown migration.

Understands the site's post template: content lives in div.col-lg-8,
sidebar cards in div.col-md-4. Dates in posts are hand-written and messy,
code blocks carry no language metadata (google code-prettify).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

# --------------------------------------------------------------------------
# Date normalization
# --------------------------------------------------------------------------

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

DAY_NAMES = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

# date tokens: typo-tolerant day names seen in the wild ("Wen.", "firday"...)
DAY_NAME_GARBAGE = re.compile(
    r"\b(wen|firday|tues|thur|thurs|weds)\b", re.I
)


def normalize_date(text: str) -> tuple[str | None, list[str]]:
    """Parse a 'Created on ...' string into an ISO 8601 date.

    Returns (date-or-None, list-of-issues).
    """
    issues: list[str] = []
    cleaned = DAY_NAME_GARBAGE.sub(" ", text)
    tokens = re.sub(r"[.,:]", " ", cleaned).lower().split()

    day = month = year = None
    time_part = ""

    for tok in tokens:
        if tok in DAY_NAMES or tok in ("on", "created", "at", "gmt", "am", "pm"):
            continue
        if re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?", tok):
            time_part = tok
        elif tok.isdigit() and len(tok) == 4:
            year = int(tok)
        elif tok.isdigit() and len(tok) <= 2 and day is None:
            day = int(tok)
        elif tok[:3] in MONTHS:
            month = MONTHS[tok[:3]]
        # any other bare number (e.g. stray seconds) is ignored

    if "timestamp" in text.lower():
        issues.append("date is the literal template placeholder TIMESTAMP")
        return None, issues

    if day is None or month is None or year is None:
        missing = []
        if day is None:
            missing.append("day")
        if month is None:
            missing.append("month")
        if year is None:
            missing.append("year (needs manual reconstruction)")
        issues.append(f"incomplete date: missing {'/'.join(missing)}")
        return None, issues

    iso = f"{year:04d}-{month:02d}-{day:02d}"
    if time_part:
        iso += f" {time_part}"
    return iso, issues


# --------------------------------------------------------------------------
# Code language detection
# --------------------------------------------------------------------------

LANG_SIGNALS: dict[str, list[tuple[str, str]]] = {
    "python": [
        (r"\bimport\s+\w+", 2), (r"\bdef\s+\w+\s*\(", 2), (r"\bprint\s*\(", 1),
        (r"\bpip\s+install", 2), (r"\bself\.", 1), (r"__name__", 2),
        (r"python3?\s+\w", 1),
    ],
    "bash": [
        (r"^\s*#!.*\b(ba|z|)sh", 4), (r"\bsudo\b", 2), (r"\bcurl\s", 2),
        (r"\bapt(-get)?\s+install", 2), (r"\bchmod\b", 2), (r"\bgit\s+(clone|add|commit|push)", 2),
        (r"\$\((.+)\)|\$\{?\w+\}?", 1), (r"\bcurl\b.*\|.*\bbash\b", 3),
        (r"^\$ ", 2),
    ],
    "c": [
        (r"#include\s*[<\"]", 3), (r"\bint\s+main\s*\(", 3), (r"\bprintf\s*\(", 1),
        (r"\bmalloc\s*\(", 2), (r"\b(HANDLE|DWORD|LPVOID|HINSTANCE)\b", 2),
        (r"WINAPI|__declspec", 2),
    ],
    "cpp": [
        (r"#include\s*<iostream", 3), (r"\bstd::", 3), (r"\bcout\s*<<", 2),
        (r"\bnamespace\s+\w+", 1),
    ],
    "javascript": [
        (r"\bfunction\s+\w+\s*\(", 2), (r"\b(const|let|var)\s+\w+\s*=", 2),
        (r"\bdocument\.", 2), (r"=>\s*{?", 1), (r"\brequire\s*\(", 2),
        (r"console\.log", 2), (r"module\.exports", 2),
    ],
    "json": [
        (r'^\s*[{[]\s*$', 2), (r'"[^"]+"\s*:\s', 2), (r'^\s*[}\]]', 1),
    ],
    "sql": [
        (r"\bSELECT\b.{0,200}\bFROM\b", 3), (r"\bUNION\s+SELECT\b", 3),
        (r"INFORMATION_SCHEMA", 2),
    ],
    "html": [
        (r"<\/?(html|head|body|div|span|p|a)\b", 2), (r"<!DOCTYPE", 3),
    ],
    "text": [
        (r"/MERGE:|/D[A-Z]", 1),  # compiler/linker flags
    ],
}


def detect_language(code: str) -> tuple[str | None, bool]:
    """Return (language-or-None, confident). When not confident the caller
    should emit a bare fence and flag the block for manual review."""
    scores: dict[str, int] = {}
    for lang, signals in LANG_SIGNALS.items():
        score = 0
        for pattern, weight in signals:
            score += weight if re.search(pattern, code, re.M | re.I) else 0
        if score:
            scores[lang] = score
    if not scores:
        return None, False
    best = max(scores, key=scores.get)  # type: ignore[arg-type]
    # single weak hit on short snippets is not trustworthy
    if scores[best] < 2:
        return None, False
    return best, True


# --------------------------------------------------------------------------
# HTML -> Markdown conversion
# --------------------------------------------------------------------------

SKIP_HEADERS = ("Categories", "Questions / Feedback", "Stickers & Donations")


def collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_href(href: str) -> str:
    """Site-absolute /blog/docs|img|assets/... asset links -> vault-relative.

    Post-to-post /blog/<name>.html links are left verbatim (decision log).
    """
    for prefix in ("/blog/docs/", "/blog/img/", "/blog/assets/"):
        if href.startswith(prefix):
            return href[len("/blog/"):]
    return href


def inline_md(node) -> str:
    """Convert an inline node (string or tag) to markdown.

    Text nodes keep their boundary whitespace (collapsed to one space) so
    punctuation hugs inline elements exactly as the HTML renders.
    """
    if isinstance(node, NavigableString):
        return re.sub(r"\s+", " ", str(node))
    tag = node
    name = tag.name
    if name == "a":
        inner = _inline_children(tag)
        return f"[{re.sub(r' {2,}', ' ', inner).strip()}]({normalize_href(tag.get('href', ''))})"
    if name in ("strong", "b", "em", "i", "code"):
        inner = _inline_children(tag).strip()
        if not inner:
            return ""
        if name == "code":
            return f"`{inner}`"
        wrap = "**" if name in ("strong", "b") else "*"
        return f"{wrap}{inner}{wrap}"
    if name == "img":
        return img_md(tag)
    if name == "iframe":
        return embed_md(tag.get("src", ""))
    if name == "br":
        return "\n"
    # span, footer inside blockquote, unknown -> passthrough
    return _inline_children(tag)


def _inline_children(tag: Tag) -> str:
    return "".join(inline_md(c) for c in tag.children)


def normalize_src(src: str) -> str:
    """Site-absolute /blog/img/... -> vault-relative img/... .

    Both resolve to the same URL once the page is served from /blog/, but
    only the relative form renders inside the blog-md/ vault.
    """
    if src.startswith("/blog/"):
        src = src[len("/blog/"):]
    return src


def img_md(tag: Tag) -> str:
    src = normalize_src(tag.get("src", ""))
    width = tag.get("width", "")
    if width:
        # markdown cannot express width; keep the HTML tag (valid in Obsidian)
        return f'<img src="{src}" width="{width}" alt="">'
    return f"![{tag.get('alt', '')}]({src})"


_YT_EMBED = re.compile(
    r"https?://(?:www\.)?youtube(?:-nocookie)?\.com/embed/([\w-]+)(?:\?(.*))?")


def embed_md(src: str) -> str:
    """<iframe>/<script src> embed -> plain markdown link placeholder.

    YouTube embeds normalize to watch URLs; gist script embeds link to the
    gist page. Styling/embedding is restored by hand or by the HTML
    pipeline later.
    """
    m = _YT_EMBED.match(src or "")
    if m:
        url = f"https://www.youtube.com/watch?v={m.group(1)}"
        start = re.search(r"start=(\d+)", m.group(2) or "")
        if start:
            url += f"&t={start.group(1)}s"
        return f"[video]({url})"
    if "gist.github.com" in (src or "") and src.endswith(".js"):
        return f"[gist]({src[:-3]})"
    return f"[embed]({src})"


def code_block_md(tag: Tag, flags: list[str], post: str) -> str:
    code = tag.get_text()
    lang, confident = detect_language(code)
    if not confident:
        flags.append(f"{post}: code block language uncertain -> "
                     f"'{collapse_ws(code[:60])}...' needs manual language tag")
        return f"```\n{code.strip()}\n```"
    return f"```{lang}\n{code.strip()}\n```"


def table_md(tag: Tag) -> str:
    rows = tag.find_all("tr")
    lines = []
    done_header = False
    for row in rows:
        cells = row.find_all(["th", "td"])
        if not cells:
            continue
        vals = [collapse_ws(c.get_text(" ")) for c in cells]
        lines.append("| " + " | ".join(vals) + " |")
        if not done_header:
            lines.append("|" + "---|" * len(vals))
            done_header = True
    return "\n".join(lines)


def list_md(tag: Tag, flags: list[str], post: str, depth: int = 0) -> str:
    out = []
    idx = 1
    for li in tag.find_all("li", recursive=False):
        content = node_children_md(li, flags, post).strip().replace("\n", " ")
        marker = f"{idx}. " if tag.name == "ol" else "- "
        if li.find(["ul", "ol"], recursive=False):
            nested = li.find(["ul", "ol"], recursive=False)
            nested.extract()
            out.append("  " * depth + marker + content)
            out.append(list_md(nested, flags, post, depth + 1))
        else:
            out.append("  " * depth + marker + content)
        if tag.name == "ol":
            idx += 1
    return "\n".join(out)


def node_children_md(tag: Tag, flags: list[str], post: str) -> str:
    """Convert the inline children of a tag to a markdown string."""
    parts = []
    for child in tag.children:
        if isinstance(child, NavigableString):
            parts.append(re.sub(r"\s+", " ", str(child)))
        elif child.name in ("ul", "ol"):
            parts.append(list_md(child, flags, post))
        else:
            parts.append(inline_md(child))
    text = "".join(parts)
    return re.sub(r" {2,}", " ", text).strip()


def block_md(tag: Tag, flags: list[str], post: str) -> str | None:
    """Convert one top-level body element to a markdown block."""
    name = tag.name
    classes = tag.get("class", [])
    if name == "p":
        if tag.find("video"):
            vid = tag.find("video")
            src = normalize_src(vid.get("src", ""))
            return f"[video]({src})"
        if tag.find("img"):
            return img_md(tag.find("img"))
        text = node_children_md(tag, flags, post)
        return text or None
    if name in ("h1", "h2", "h3", "h4", "h5", "h6"):
        # post h1 is the frontmatter title; shift body headings one level up:
        # h3 -> ##, h4 -> ###, h5 -> ####
        level = max(2, int(name[1]) - 1)
        text = collapse_ws(tag.get_text(" "))
        return f"{'#' * level} {text}"
    if name == "pre":
        return code_block_md(tag, flags, post)
    if name == "img":
        return img_md(tag)
    if name == "hr":
        return "---"
    if name in ("ul", "ol"):
        return list_md(tag, flags, post)
    if name == "blockquote":
        inner = node_children_md(tag, flags, post)
        return "\n".join("> " + l for l in inner.splitlines())
    if name == "table":
        return table_md(tag)
    if name in ("div", "span", "section"):
        return node_children_md(tag, flags, post) or None
    if name == "a":
        # top-level anchor (often wrapping an image): keep the link target
        if tag.find("img") is not None:
            return f"[{img_md(tag.find('img'))}]({tag.get('href', '')})"
        return inline_md(tag) or None
    if name == "iframe":
        return embed_md(tag.get("src", ""))
    if name == "script":
        src = tag.get("src", "")
        return embed_md(src) if src else None
    return None


def is_header_block(tag: Tag) -> bool:
    """Header chrome: title h1, 'go back' lead p, 'Created on' p, hr, preview img."""
    if tag.name == "hr":
        return True
    if tag.name == "h1":
        return True
    if tag.name == "p":
        text = tag.get_text(" ", strip=True)
        if text.startswith("Created on"):
            return True
        if "lead" in tag.get("class", []) and tag.find("a", href="/blog/"):
            return True
        return False
    if tag.name == "img":
        return True
    return False


# --------------------------------------------------------------------------
# Sidebar extraction
# --------------------------------------------------------------------------

@dataclass
class SidebarCard:
    title: str
    image: str | None = None
    text: str | None = None
    links: list[dict[str, str]] = field(default_factory=list)
    html: str | None = None

    def to_dict(self) -> dict:
        d: dict = {"title": self.title}
        if self.image:
            d["image"] = self.image
        if self.text:
            d["text"] = self.text
        d["links"] = self.links
        if self.html:
            d["html"] = self.html
        return d


def extract_sidebar(sidebar_col: Tag, flags: list[str], post: str) -> list[dict]:
    cards: list[dict] = []
    for card in sidebar_col.find_all("div", class_="card"):
        header = card.find(["h5", "h6"], class_="card-header")
        title = collapse_ws(header.get_text(" ")) if header else "(untitled)"
        if title in SKIP_HEADERS:
            continue
        sc = SidebarCard(title=title)
        body = card.find("div", class_="card-body") or card
        img = body.find("img")
        if img and img.get("src"):
            sc.image = img["src"]
        # link labels/urls
        seen = set()
        for a in body.find_all("a"):
            label = collapse_ws(a.get_text(" "))
            href = a.get("href", "")
            if label and href and (label, href) not in seen:
                seen.add((label, href))
                sc.links.append({"label": label, "url": href})
        # free text = all <p> text that isn't inside an <a>
        texts = []
        for p in body.find_all("p"):
            if p.find_parent("a"):
                continue
            t = collapse_ws(p.get_text(" "))
            if t:
                texts.append(t)
        if texts:
            sc.text = "\n".join(texts)
        if not sc.links and not sc.text and not sc.image:
            # non-link embeds (script/iframe badges etc): keep raw HTML so
            # the HTML pipeline can restore them verbatim
            leftover = [c for c in body.children if isinstance(c, Tag)]
            if leftover:
                sc.html = "\n".join(str(c) for c in leftover).strip()
        if not sc.links and not sc.text and not sc.image and not sc.html:
            flags.append(f"{post}: sidebar card '{title}' has no extractable content")
        cards.append(sc.to_dict())
    return cards


# --------------------------------------------------------------------------
# Post model
# --------------------------------------------------------------------------

CATEGORIES = ["writeup", "p3ng0s", "malware", "projects", "research",
              "havoc", "tutorials", "softwaredev"]

# Ordered: first matching rule wins. Matched against filename + title only
# (body text would misfire: e.g. a malware post mentioning havoc).
CATEGORY_RULES: list[tuple[str, list[str]]] = [
    ("p3ng0s", ["p3ng0s", "pengos"]),
    ("havoc", ["havoc"]),
    ("writeup", ["tryhackme", "writeup", "wreath", "prolab", "ctf", "offsec"]),
    ("malware", ["malware", "weaponiz", "shellcode", "maldev", "mimikatz",
                 "rootkit", "virus", "ntdll", "evasion", "evasive"]),
    ("tutorials", ["tutorial", "setup", "intro", "getting started",
                   "how to", "guide", "beginner"]),
    ("softwaredev", ["code", "package", "vim", "aur", "ide", "api",
                     "developer", "software"]),
    ("projects", ["devlog", "release", "xss-bomb", "xss_bomb", "pwa",
                  "builder", "generator", "wallpaper"]),
]

CATEGORY_OVERRIDES_PATH = Path(__file__).parent / "categories.json"


def load_category_overrides() -> dict[str, str]:
    if CATEGORY_OVERRIDES_PATH.exists():
        return json.loads(CATEGORY_OVERRIDES_PATH.read_text(encoding="utf-8"))
    CATEGORY_OVERRIDES_PATH.write_text("{}\n", encoding="utf-8")
    return {}


def infer_category(name: str, title: str) -> str | None:
    hay = f"{name} {title}".lower()
    for category, keywords in CATEGORY_RULES:
        if any(kw in hay for kw in keywords):
            return category
    return None


@dataclass
class Post:
    name: str
    title: str
    date: str | None
    body_md: str
    sidebar: list[dict]
    description: str | None
    category: str = "research"
    issues: list[str] = field(default_factory=list)

    def frontmatter(self) -> str:
        def q(s: str) -> str:
            return json.dumps(s)  # JSON strings are valid YAML

        lines = [
            "---",
            f"title: {q(self.title)}",
            "author: p4p1",
        ]
        lines.append(f"date: {self.date}" if self.date else "date: null")
        lines.append(f"category: {self.category}")
        if self.description:
            lines.append(f"description: {q(self.description)}")
        lines.append("---")
        return "\n".join(lines)

    def to_markdown(self) -> str:
        return f"{self.frontmatter()}\n\n{self.body_md.strip()}\n"


def parse_post(html_path: Path, description: str | None = None) -> Post:
    name = html_path.stem
    flags: list[str] = []

    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "lxml")

    content_col = soup.select_one(".col-lg-8") or soup.body
    sidebar_col = soup.select_one(".col-md-4")

    h1 = content_col.find("h1") if content_col else None
    title = collapse_ws(h1.get_text(" ")) if h1 else html_path.stem

    date_text = ""
    for p in content_col.find_all("p"):
        if p.get_text(" ", strip=True).startswith("Created on"):
            date_text = p.get_text(" ", strip=True)
            break
    date, date_issues = normalize_date(date_text or "")
    flags.extend(date_issues)

    body_blocks: list[str] = []
    if content_col:
        header_imgs: list[str] = []
        body_started = False
        for child in content_col.children:
            if not isinstance(child, Tag):
                continue
            if not body_started:
                if is_header_block(child):
                    if child.name == "img":
                        header_imgs.append(img_md(child))
                    continue
                body_started = True
            md = block_md(child, flags, name)
            if md is not None and md.strip():
                body_blocks.append(md.strip())
        # the banner/preview image: last image in the header region
        if header_imgs:
            if len(header_imgs) > 1:
                flags.append(
                    f"{name}: multiple images in header region, "
                    f"last one used as banner (others kept in body review)")
            body_blocks.insert(0, header_imgs[-1])

    sidebar = []
    if sidebar_col:
        sidebar = extract_sidebar(sidebar_col, flags, name)

    # category: explicit override > keyword inference > fallback research
    overrides = load_category_overrides()
    category = None
    if name in overrides:
        category = overrides[name]
        if category not in CATEGORIES:
            flags.append(f"{name}: categories.json override '{category}' "
                         f"is not in CATEGORIES {CATEGORIES}")
    else:
        category = infer_category(name, title)
        if category is None:
            category = "research"
            flags.append(f"{name}: category defaulted to 'research' — "
                         f"set it in _tools/categories.json")

    return Post(
        name=name,
        title=title,
        date=date,
        body_md="\n\n".join(body_blocks),
        sidebar=sidebar,
        description=description,
        category=category,
        issues=flags,
    )


# --------------------------------------------------------------------------
# RSS description lookup
# --------------------------------------------------------------------------

def rss_descriptions(rss_path: Path) -> dict[str, str]:
    """Regex-based extraction: the RSS XML contains literal '<' (e.g. '<3')
    that a strict XML parser would drop."""
    import html as html_lib

    raw = rss_path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for item in re.findall(r"<item>(.*?)</item>", raw, re.S):
        link_m = re.search(r"<link>(.*?)</link>", item, re.S)
        desc_m = re.search(r"<description>(.*?)</description>", item, re.S)
        if link_m and desc_m:
            fname = link_m.group(1).strip().rsplit("/", 1)[-1]
            out[fname] = html_lib.unescape(desc_m.group(1)).strip()
    return out


# --------------------------------------------------------------------------
# Asset references
# --------------------------------------------------------------------------

def asset_refs(html: str) -> list[str]:
    """All site-relative asset refs: img/..., /blog/img/..., /assets/...

    Includes src attributes plus <video> sources.
    """
    refs = re.findall(r'src="([^"]+)"', html)
    refs += re.findall(r'<video[^>]*\ssrc="([^"]+)"', html)
    out = []
    for r in refs:
        if r.startswith("/blog/"):
            r = r[len("/blog/"):]
        if r.startswith(("img/", "/assets/")):
            out.append(r)
    return out


def referenced_img_dirs(html: str) -> set[str]:
    """The distinct img/<dir>/ folder names a post's assets live in."""
    return {ref.split("/")[1] for ref in asset_refs(html)
            if ref.startswith("img/") and "/" in ref[4:]}

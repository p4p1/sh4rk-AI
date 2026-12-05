#!/usr/bin/env python3
"""Set the vibe tax for a vibecoded tool in every catalog spot.

One command, three locations (all must agree or the catalogs drift):
  vibe/<tool>/README.md   the "*It cost me X$ to vibecode!*" line
  README.md               the vibe tax table row + the Total row
  docs/index.html         the PROJECTS card's tax field

Usage:
  ./set_vibe_tax.py <tool> <price>          set the tax everywhere
  ./set_vibe_tax.py <tool> <price> --check  report drift, change nothing
  ./set_vibe_tax.py --list                  print the current ledger

Options:
  --row LABEL   target an edition row (aspx-webshell's "hacker elite
                 version") instead of the primary row. With --row you must
                 pass --line N (which tax line in the folder README the
                 edition maps to), and the site card is left untouched —
                 the card represents the primary tool only.

Exits 0 when every location is at the target (or already was),
1 on a missing location, a missing table row or checked drift.
"""
import argparse
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT_README = REPO / "README.md"
TAX_LINE = re.compile(r"^(\*It cost me )[\d.]+\$")
PLACEHOLDER = re.compile(r"\s*\(placeholder[^)]*\)\s*$")
ROW_TOTAL = re.compile(r"\|\s*\[`vibe/[^\]]+`\]\([^)]*\)\s*\|\s*([\d.]+)\$")
TOTAL_ROW = re.compile(r"(\|\s*\*\*Total\*\*\s*\|\s*\*\*)[\d.]+\$")


def parse_price(raw):
    s = str(raw).strip().replace("$", "").strip()
    try:
        value = Decimal(s)
    except InvalidOperation:
        raise SystemExit(f"bad price: {raw!r} — expected something like 0.50 or 0.50$")
    if value < 0:
        raise SystemExit("price cannot be negative")
    return f"{value:.2f}$"


def current_price(line):
    m = re.search(r"[\d.]+\$", line)
    return m.group(0) if m else None


def update_folder_readme(name, price, nth, check):
    path = REPO / "vibe" / name / "README.md"
    if not path.is_file():
        return False, f"missing {path.relative_to(REPO)}"
    lines = path.read_text().splitlines()
    idxs = [i for i, l in enumerate(lines) if l.lstrip().startswith("*It cost me")]
    if not idxs:
        if check:
            return True, "would insert a tax line after the title heading"
        for i, l in enumerate(lines):
            if l.startswith("# "):
                lines[i + 1:i + 1] = ["", f"*It cost me {price} to vibecode!*"]
                break
        else:
            return False, "no tax line and no '# ' heading to insert one after"
    else:
        if nth > len(idxs):
            return False, f"README has {len(idxs)} tax line(s), --line {nth} requested"
        i = idxs[nth - 1]
        line = lines[i]
        cur = current_price(line)
        if check:
            if cur == price:
                return True, f"tax line {nth} already at {price}"
            return False, f"tax line {nth} is '{cur}', target {price}"
        line = PLACEHOLDER.sub("", line)
        line, n = TAX_LINE.subn(r"\g<1>" + price, line)
        if n == 0:
            return False, f"tax line {i + 1} has no price to replace: {line!r}"
        lines[i] = line
    path.write_text("\n".join(lines) + "\n")
    return True, f"tax line {nth} set to {price}"


def update_root_table(name, price, row_label, check):
    text = ROOT_README.read_text()
    label = f"vibe/{name}" + (f" ({row_label})" if row_label else "")
    row = re.search(r"(\|\s*\[`" + re.escape(label) + r"`\]\([^)]*\)\s*\|\s*)([\d.]+\$)", text)
    if not row:
        return False, f"no table row for '{label}' in README.md"
    if check:
        if row.group(2) == price:
            return True, f"row '{label}' already at {price}"
        return False, f"row '{label}' tax is '{row.group(2)}', target {price}"
    text = re.sub(r"(\|\s*\[`" + re.escape(label) + r"`\]\([^)]*\)\s*\|\s*)[\d.]+\$",
                  r"\g<1>" + price, text, count=1)
    rows = ROW_TOTAL.findall(text)
    total = f"{sum((Decimal(p) for p in rows), Decimal('0')):.2f}$"
    text = TOTAL_ROW.sub(r"\g<1>" + total, text, count=1)
    ROOT_README.write_text(text)
    return True, f"row '{label}' set to {price}, total now {total}"


def update_site_card(name, price, check):
    path = REPO / "docs" / "index.html"
    text = path.read_text()
    m = re.search(r"const PROJECTS = \[(.*?)\n\];", text, re.S)
    if not m:
        return False, "PROJECTS array not found in docs/index.html"
    cur = re.search(r'title:\s*"' + re.escape(name) + r'".*?tax:\s*"([^"]*)"', m.group(1), re.S)
    if not cur:
        return False, f"no card with title '{name}' (or card has no tax field)"
    if check:
        if cur.group(1) == price:
            return True, "card already at " + price
        return False, f"card tax is '{cur.group(1)}', target {price}"
    block = re.sub(r'(title:\s*"' + re.escape(name) + r'".*?tax:\s*")[^"]*(")',
                   lambda g: g.group(1) + price + g.group(2), m.group(1), count=1)
    path.write_text(text[:m.start(1)] + block + text[m.end(1):])
    return True, "card set to " + price


def ledger():
    text = ROOT_README.read_text()
    rows = re.findall(r"^\|\s*\[`vibe/([^\]]+)`\]\([^)]*\)\s*\|\s*([\d.]+\$)", text, re.M)
    for label, tax in rows:
        print(f"{tax:>8}  vibe/{label}")
    total = sum((Decimal(t.rstrip("$")) for _, t in rows), Decimal("0"))
    print(f"{'':>8}  ------")
    print(f"{f'{total:.2f}$':>8}  TOTAL ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description="Set a vibecoded tool's price in every catalog spot.")
    ap.add_argument("tool", nargs="?", help="folder name under vibe/ (e.g. dossier)")
    ap.add_argument("price", nargs="?", help="the vibe tax, e.g. 0.50 or 0.50$")
    ap.add_argument("--row", help="target an edition table row (e.g. 'hacker elite version')")
    ap.add_argument("--line", type=int, help="which tax line in the folder README (default: 1, or must be explicit with --row)")
    ap.add_argument("--check", action="store_true", help="report drift without writing anything")
    ap.add_argument("--list", action="store_true", help="print the current vibe tax ledger and exit")
    args = ap.parse_args()

    if args.list:
        ledger()
        return
    if not args.tool or not args.price:
        ap.error("need a tool and a price (or --list)")
    if not (REPO / "vibe" / args.tool).is_dir():
        raise SystemExit(f"no such tool: vibe/{args.tool}/")

    price = parse_price(args.price)
    if args.row and args.line is None:
        raise SystemExit("--row needs --line N: which tax line in the folder README the edition row maps to")
    nth = args.line if args.line is not None else 1

    steps = [
        ("vibe/%s/README.md" % args.tool, lambda: update_folder_readme(args.tool, price, nth, args.check)),
        ("README.md table row", lambda: update_root_table(args.tool, price, args.row, args.check)),
    ]
    if args.row:
        steps.append(("docs/index.html card", lambda: (True, "skipped — the card represents the primary tool, not the edition")))
    else:
        steps.append(("docs/index.html card", lambda: update_site_card(args.tool, price, args.check)))

    failures = 0
    for label, fn in steps:
        ok, msg = fn()
        if not ok:
            failures += 1
        print(f"[{'OK' if ok else 'FAIL'}] {label}: {msg}")
    if failures:
        print(f"{failures} location(s) not at {price}", file=sys.stderr)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()

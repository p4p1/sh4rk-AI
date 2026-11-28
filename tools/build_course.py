#!/usr/bin/env python3
"""Splice a course-data.js into the skool template -> single-file course.

Usage:
  ./build_course.py course-data.js [-o index.html] [--template path.html]

Defaults: template = the repo copy at vibe/skool/template.html (falls back
to the raw GitHub URL), output = stdout.

Replaces the demo <script> block that follows the COURSE-DATA:START marker
with your course object. Markers and the generic engine are left untouched.
Positional splice only — never searches for the END marker text, which also
appears inside the template's instructional comment and would mis-slice.
"""
import argparse
import sys
import urllib.request
from pathlib import Path

REPO_TEMPLATE = Path(__file__).resolve().parents[1] / "vibe" / "skool" / "template.html"
RAW_TEMPLATE = "https://github.com/p4p1/sh4rk-AI/raw/main/vibe/skool/template.html"


def load_template(path):
    p = Path(path) if path else REPO_TEMPLATE
    if p.is_file():
        return p.read_text()
    req = urllib.request.Request(RAW_TEMPLATE, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode()


def splice(template, data):
    start = template.index("COURSE-DATA:START")
    so = template.index("<script>", start)
    sc = template.index("</script>", so) + len("</script>")
    return template[:so] + "<script>\n" + data.strip() + "\n</script>" + template[sc:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course", help="course-data.js containing `const COURSE = {...}`")
    ap.add_argument("-o", "--output", help="output file (default stdout)")
    ap.add_argument("--template", help="path to template.html (default: repo copy)")
    args = ap.parse_args()

    data = Path(args.course).read_text()
    if "const COURSE" not in data:
        sys.exit("error: no `const COURSE` in input")
    out = splice(load_template(args.template), data)

    checks = [
        ("COURSE-DATA:START marker", "COURSE-DATA:START" in out),
        ("COURSE-DATA:END marker", "COURSE-DATA:END" in out),
        ("demo course gone", "id: 'skool-demo'" not in out),
        ("engine present", "function init()" in out),
    ]
    for label, ok in checks:
        print(f"check: {label}: {'OK' if ok else 'FAIL'}", file=sys.stderr)
    if not all(ok for _, ok in checks):
        sys.exit(1)

    if args.output:
        Path(args.output).write_text(out)
        print(f"wrote {args.output} ({len(out)} bytes)", file=sys.stderr)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
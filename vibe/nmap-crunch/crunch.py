#!/usr/bin/env python3
"""nmap-crunch: turn nmap -oN output into compact structured loot.

Reduce before the model: paste raw scans, get one line per open port.
Stdlib only. Authorized targets only.

Usage:
  crunch.py scan.txt            # TSV: host<TAB>port<TAB>proto<TAB>service<TAB>version
  crunch.py scan.txt --json     # JSON records
  crunch.py - < scan.txt        # stdin
"""
import json
import re
import sys

PORT_RE = re.compile(r"^(\d+)/(tcp|udp)\s+(open|open|filtered)\s+(\S+)(?:\s+(.*))?")
HOST_RE = re.compile(r"^Nmap scan report for\s+(?:.*)\((\d+\.\d+\.\d+\.\d+)\)")


def crunch(text):
    host, out = None, []
    for line in text.splitlines():
        m = HOST_RE.match(line)
        if m:
            host = m.group(1)
            continue
        m = PORT_RE.match(line.strip())
        if m:
            port, proto, _state, service, version = m.groups()
            out.append({
                "host": host or "?",
                "port": int(port),
                "proto": proto,
                "service": service,
                "version": (version or "").strip(),
            })
    return out


def main(argv):
    src = argv[1] if len(argv) > 1 and argv[1] != "--json" else "-"
    as_json = "--json" in argv
    text = sys.stdin.read() if src == "-" else open(src).read()
    records = crunch(text)
    if as_json:
        print(json.dumps(records))
    else:
        for r in records:
            print(f"{r['host']}\t{r['port']}\t{r['proto']}\t{r['service']}\t{r['version']}")
    return 0 if records else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

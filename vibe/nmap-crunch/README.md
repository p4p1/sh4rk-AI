# nmap-crunch

*It cost me 0.01$ to vibecode!*

Origin story: a *lol have fun* idea — the prompt was literally
"you do whatever you want", and the AI picked this. First brick of the
report pipeline.

Raw nmap `-oN` output in, one compact record per open port out. Built for the
report pipeline's *reduce before the model* rule: scrollback stays out of the
context window, the AI only sees structured loot.

## Usage

```bash
python3 crunch.py scan.txt          # TSV: host  port  proto  service  version
python3 crunch.py scan.txt --json   # JSON records
crunch.py - < scan.txt              # stdin
```

Exit code `1` when nothing crunchable was found (handy in pipelines).

## Notes

- stdlib only, single file, no deps.
- Matches `Nmap scan report for ... (<ip>)` host lines + `<port>/<proto> open|filtered <service> [version]` lines.
- Authorized targets only.

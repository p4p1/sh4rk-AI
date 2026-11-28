#!/usr/bin/env bash
# Status-check URLs (YouTube embeds, images, pages) before embedding them.
# Follows redirects; prints code + content-type + final URL per argument.
# usage: ./urlcheck.sh URL [URL ...]
UA="Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
for u in "$@"; do
  curl -sL -o /dev/null -w "%{http_code}  %{content_type}  %{url_effective}\n" -A "$UA" --max-time 20 "$u"
done
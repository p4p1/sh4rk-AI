# website-to-markdown-project

*It cost me 10$ to vibecode!*

Phase 1 of the blog migration. My website's blog was 86 standalone
hand-written HTML pages — every post carrying its own duplicated
Bootstrap chrome, sidebar widgets, prettify script tags — and the only
way to write a new post was to copy-paste an old one and hack at it.
This project ported the entire blog into Obsidian-flavored markdown so
future posts get written in the vault, and HTML becomes a generated
artifact instead of the source.

Hard rules, set before a single post moved:

- **filenames never change** — `post-name.html` becomes `post-name.md`,
  same basename, so 6 years of backlinks, RSS entries and sitemaps stay
  intact
- **asset geometry is preserved** — `img/<postname>/` mirrors verbatim,
  so paths resolve identically in Obsidian and in regenerated HTML

The agent built the whole conversion kit in `_tools/`: a batch
HTML→markdown extractor with per-block code language detection, an
external image ripper (39/43 hotlinked banners pulled local), an auditor
flagging broken assets / malformed dates / uncertain languages, and a
URL live-checker that swept all **220 external URLs** referenced by the
posts (13 dead found, documented). Sidebar widgets were extracted to
`sidebar.json` as reference data for the redesign. All 86 posts
converted, every date normalized to ISO 8601.

`PROJECT.md` is the full spec + decision log the sessions ran against —
why internal links keep their `.html` hrefs verbatim, how the missing
`wreath-report` year was reconstructed from the RSS pubDate, what was
flagged for manual review. The blog itself lives on my website,
outside this repo.

Phase 2 — building the site back out of the vault — is
[`markdown-back-to-a-better-website`](../markdown-back-to-a-better-website/).

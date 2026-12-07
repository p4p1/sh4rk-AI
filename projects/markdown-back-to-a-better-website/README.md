# markdown-back-to-a-better-website

*It cost me 10$ to vibecode!*

Phase 2 of the blog migration — the return leg. Phase 1
([`website-to-markdown-project`](../website-to-markdown-project/))
pulled all 86 posts out of hand-written HTML into the Obsidian vault;
this project (**bloggen**) built the pipeline that turns the vault back
into a live static site, so a post is written in Obsidian exactly once
and the HTML regenerates forever:

- **custom pure-CSS Hugo theme** — category chips filtering client-side,
  sticky table of contents, merged merch/sponsor card, image lightbox,
  no framework, no JS dependencies beyond what the filter needs
- **exporter that never touches the vault** — stages posts + ~790 image
  assets into an external cache, injects frontmatter overrides, and
  builds with Hugo in ~0.3s
- **verbatim output filenames** — `<slug>.html`, same as the old
  hand-written pages, so nothing that ever linked to the blog breaks
- **per-post external references** ported from the old sidebar JSON into
  source frontmatter (`external_links:`), rendered as a card
- **RSS feed**, and every output link relative so the whole site mounts
  at `<site>/blog/` instead of the site root

`PROJECT.md` is the context-reset handoff from the sessions that built
it — locked decisions, the image-link archaeology (833 refs
canonicalized across 85 files), the Hugo gotchas that cost debugging
time, and the fresh-context TODO list. The production code and the live
site live outside this repo; this folder is the documentation record.

# Anna Fedorova – researcher portfolio site

Static personal website served by GitHub Pages from `main` at https://a-fedorova.github.io.
Plain HTML/CSS, no framework, no build step. Each page holds its own `<style>` and `<script>` inline.

## Files
- `index.html` – portfolio. Left `aside.panel` = photo, name, contacts list (Email, Affiliation → ZHAW profile, Location, LinkedIn, Google Scholar). Main sections: `#intro`, `#about`, `#community`, `#focus`, `#experience`, `#publications`.
- `trustworthy-ai-circle.html` – Trustworthy AI Circle meetup page: `#about`, `#events` (next event on Luma + past sessions), `#library` (use-case posters).
- `assets/` – logos and sponsor marks (ZHAW, DIZH, SCRAI, TAI Circle).
- `use_case_library/` – full-size PNG posters; `use_case_library/web/` – JPG versions used on the page. Add new posters in both.
- `FEDO_8967_large.jpg` – portrait.

## Style conventions
- Fonts: Figtree (body) and Geist (headings) from Google Fonts.
- Colours only via CSS tokens: `--accent-*`, `--accent2-*`, `--neutral-*`, `--text`, `--muted`, `--bg`, `--card`, `--divider`.
- Lists of items use `.rows > .row` (`.when` · title/`.sub` · `.kind`). A section header with a link on the right uses `.head-row`.
- External links: `target="_blank" rel="noopener"`.

## Latest papers (automatic)
- The `#publications` list between `<!-- publications:start -->` and `<!-- publications:end -->` is generated – don't hand-edit it.
- Source: Anna's ORCID **0000-0003-1409-9091** (public API, no key). `scripts/update_publications.py <ORCID> [count]` rewrites that block; stdlib only.
- `.github/workflows/update-publications.yml` runs it every Monday 05:00 UTC (and on "Run workflow") and commits if the list changed. Shows the 3 newest works, no citation counts.
- If ORCID has no public works the script exits non-zero and the page is left as is. As of 2026-12 the ORCID record had no public works yet.
- Don't use OpenAlex for author lookup: its "A. Fedorova" profile merges several different researchers.
- "All publications →" links to Google Scholar: https://scholar.google.com/citations?user=mQLWl40AAAAJ&hl=en

## Working here
- Preview locally: `python -m http.server 8765` in the repo root, open http://localhost:8765.
- Work on a feature branch and merge to `main` to publish; Pages rebuilds in about a minute.
- Owner preferences: keep the existing look; keep requests and edits small and targeted (token-efficient); read only the page a task touches.

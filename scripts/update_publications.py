"""Refresh the "Latest papers" list in index.html from a public ORCID record.

Reads the newest works from the ORCID public API (no key needed) and rewrites
the HTML between the <!-- publications:start --> and <!-- publications:end -->
markers in index.html. Uses only the Python standard library.

Usage: python scripts/update_publications.py <ORCID iD> [count]
Run weekly by .github/workflows/update-publications.yml.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

API = "https://pub.orcid.org/v3.0"
PAGE = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- publications:start -->", "<!-- publications:end -->"

KIND = {
    "journal-article": "Article",
    "book-chapter": "Book chapter",
    "book": "Book",
    "conference-paper": "Paper",
    "conference-abstract": "Abstract",
    "conference-poster": "Poster",
    "preprint": "Preprint",
    "report": "Report",
    "working-paper": "Working paper",
    "dissertation-thesis": "Thesis",
    "dataset": "Dataset",
}


def get(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def val(node, *keys):
    for k in keys:
        if not isinstance(node, dict):
            return None
        node = node.get(k)
    return node


def date_key(work):
    d = work.get("publication-date") or {}
    return tuple(int(val(d, k, "value") or 0) for k in ("year", "month", "day"))


def link(work):
    ids = val(work, "external-ids", "external-id") or []
    for i in ids:
        if i.get("external-id-type") == "doi":
            doi = i["external-id-value"].strip()
            doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi, flags=re.I)
            return "https://doi.org/" + doi
    for i in ids:
        url = val(i, "external-id-url", "value")
        if url:
            return url
    return val(work, "url", "value")


def authors(work):
    people = val(work, "contributors", "contributor") or []
    names = [val(p, "credit-name", "value") for p in people]
    names = [n for n in names if n]
    if not names:
        return None
    first = names[0]
    if "," not in first and " " in first:  # "Anna Fedorova" -> "Fedorova, A."
        given, family = first.rsplit(" ", 1)
        first = f"{family}, {given[0]}."
    return first + (" et al." if len(names) > 1 else "")


def row(work):
    title = html.escape(val(work, "title", "title", "value") or "Untitled")
    url = link(work)
    if url:
        title = f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{title}</a>'
    year = val(work, "publication-date", "year", "value") or ""
    venue = val(work, "journal-title", "value")
    sub = " · ".join(
        x for x in (html.escape(authors(work) or ""), venue and f"<em>{html.escape(venue)}</em>") if x
    )
    kind = KIND.get(work.get("type"), "Publication")
    return (
        '        <div class="row">\n'
        f'          <span class="when">{year}</span>\n'
        f'          <div><div class="title">{title}</div><div class="sub">{sub}</div></div>\n'
        f'          <span class="kind">{kind}</span>\n'
        "        </div>"
    )


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: update_publications.py <ORCID iD> [count]")
    orcid = sys.argv[1].strip()
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 3

    groups = get(f"/{orcid}/works").get("group", [])
    # One summary per group (ORCID already merges duplicates); keep the newest.
    summaries = sorted((g["work-summary"][0] for g in groups), key=date_key, reverse=True)[:count]
    if not summaries:
        sys.exit("No works found on this ORCID record; leaving the page unchanged.")

    codes = ",".join(str(s["put-code"]) for s in summaries)
    details = [b["work"] for b in get(f"/{orcid}/works/{codes}")["bulk"] if "work" in b]
    details.sort(key=date_key, reverse=True)

    page = PAGE.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(page):
        sys.exit("Markers not found in index.html")
    block = START + "\n" + "\n".join(row(w) for w in details) + "\n        " + END
    PAGE.write_text(pattern.sub(lambda _: block, page, count=1), encoding="utf-8", newline="\n")
    print(f"Wrote {len(details)} papers to {PAGE.name}")


if __name__ == "__main__":
    main()

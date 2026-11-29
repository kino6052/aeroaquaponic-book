#!/usr/bin/env python3
"""One reading of build/pages.json shared by the markdown and HTML builders.

The book alternates prose pages with full-page photos that carry a pull quote.
Everything else is a heading page (PART / CHAPTER / section).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = json.loads((ROOT / "build" / "pages.json").read_text(encoding="utf-8"))

SMALL = {"a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "by",
         "with", "at", "as", "from"}
ROMAN = {"i", "ii", "iii", "iv", "v", "vi"}
RESOURCES = range(45, 50)


def title_case(s: str) -> str:
    out = []
    for i, w in enumerate(s.lower().split()):
        core = w.strip(":,.!?-")
        if core in ROMAN:
            out.append(w.upper())
        elif i and core in SMALL:
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def merge_page_breaks() -> None:
    """A sentence running over a page break stays one paragraph."""
    for i in range(len(PAGES) - 1):
        cur, nxt = PAGES[i], PAGES[i + 1]
        if not cur["paras"] or not nxt["paras"] or cur["image"] or cur["upper"]:
            continue
        if cur["page"] in RESOURCES:      # those pages end with a URL
            continue
        if cur["paras"][-1][-1] not in '.:!?"”':
            cur["paras"][-1] += " " + nxt["paras"].pop(0)


def contents() -> list[tuple[str, str]]:
    lines = PAGES[2]["paras"][1:]
    rows = []
    for i, line in enumerate(lines):
        if line.startswith("PART"):
            sub = lines[i + 1] if i + 1 < len(lines) and not lines[i + 1].startswith("CHAPTER") \
                  and not lines[i + 1].isdigit() else ""
            rows.append(("part", f"{title_case(line)}: {title_case(sub)}" if sub else title_case(line)))
        elif line.startswith("CHAPTER"):
            rows.append(("chapter", title_case(line)))
        elif line.isdigit() or line.isupper() and rows and rows[-1][0] == "part":
            continue
        else:
            rows.append(("plain", title_case(line)))
    return rows


def build() -> list[dict]:
    merge_page_breaks()
    items = []
    for p in PAGES:
        n, paras, img = p["page"], p["paras"], p["image"]
        if n == 1:
            items.append({"kind": "cover", "image": img})
        elif n == 2:
            items.append({"kind": "epigraph", "quote": paras[0], "image": img})
        elif n == 3:
            items.append({"kind": "contents", "rows": contents()})
        elif n == 4:
            items.append({"kind": "section", "title": "Introduction"})
            body = paras
            if body:
                items.append({"kind": "prose", "paras": body, "page": n})
        elif n in (32, 45, 50, 52):
            items.append({"kind": "section", "title": title_case(paras[0])})
            body = paras[1:]
            if n == 32:
                items.append({"kind": "figure", "quote": None, "image": img})
            if body:
                items.append({"kind": "prose", "paras": body, "page": n})
        elif n in (6, 26):
            items.append({"kind": "part", "title": title_case(paras[0])})
        elif n in (7, 20, 27):
            items.append({"kind": "chapter", "title": title_case(paras[0])})
        elif img and p["chars"] < 250:
            items.append({"kind": "figure", "quote": " ".join(paras), "image": img})
        else:
            items.append({"kind": "prose", "paras": paras, "page": n,
                          "resources": n in RESOURCES})
    return items

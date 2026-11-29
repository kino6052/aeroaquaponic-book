#!/usr/bin/env python3
"""Render build/pages.json to book.md (the text source of truth)."""
from model import ROOT, build


def render(items: list[dict]) -> str:
    out = [
        "<!--",
        "Source: Aeroaquaponic - Unplugging from Consumerism.pdf",
        "        (Project Archers / Stage 3. Knowledge spreading, 53 pages, Alpha Edition)",
        "Text: pdftotext -bbox-layout, blocks kept as paragraphs, original spelling kept.",
        "Images: pdfimages, re-encoded smaller (max 1600 px wide, JPEG q80) — content untouched.",
        "-->",
    ]
    for it in items:
        kind = it["kind"]
        if kind == "cover":
            out += ["", "# Aeroaquaponic", "", "**Free eBook — Alpha Edition**", "",
                    "## Unplugging from Consumerism", "", "*Kirill Novik*", "",
                    f"![Cover](images/{it['image']})"]
        elif kind == "epigraph":
            out += ["", f"> {it['quote']}", "", f"![Epigraph](images/{it['image']})"]
        elif kind == "contents":
            out += ["", "## Contents", ""]
            for level, text in it["rows"]:
                if level == "part":
                    out.append(f"- **{text}**")
                elif level == "chapter":
                    out.append(f"  - {text}")
                else:
                    out.append(f"- {text}")
        elif kind == "part":
            out += ["", f"# {it['title']}"]
        elif kind in ("chapter", "section"):
            out += ["", f"## {it['title']}"]
        elif kind == "figure":
            if it["quote"]:
                out += ["", f"![Pull quote](images/{it['image']})", "", f"> {it['quote']}"]
            else:
                out += ["", f"![](images/{it['image']})"]
        elif kind == "prose":
            out.append("")
            for para in it["paras"]:
                out += [para, ""]
    text = "\n".join(out)
    while "\n\n\n\n" in text:
        text = text.replace("\n\n\n\n", "\n\n")
    return text.strip() + "\n"


def main() -> None:
    text = render(build())
    (ROOT / "book.md").write_text(text, encoding="utf-8")
    print(f"book.md: {len(text.split())} words, {text.count('<!-- p.')} page markers")


if __name__ == "__main__":
    main()

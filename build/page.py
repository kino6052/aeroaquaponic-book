#!/usr/bin/env python3
"""Render build/pages.json to book.html: reflowable prose, full-page photos,
A4 print size so build/render.sh can turn it into book.pdf."""
import html as H
import re
from pathlib import Path

from model import ROOT, build

E = H.escape

CSS = """
@page { size: 210mm 297mm; margin: 0; }
:root { --ink: #111; --paper: #fff; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--paper); color: var(--ink); }
body { font-family: "Liberation Serif", "Bitstream Charter", Georgia, serif;
       font-size: 10.8pt; line-height: 1.63;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
section { page-break-after: always; break-after: page; page-break-inside: auto; }
section:last-child { page-break-after: auto; break-after: auto; }

/* full-bleed photo pages */
.photo { position: relative; width: 210mm; height: 297mm; overflow: hidden;
         background: #000; }
.photo img { position: absolute; inset: 0; width: 100%; height: 100%;
             object-fit: cover; }
.photo .shade { position: absolute; inset: 0;
                background: linear-gradient(180deg, rgba(0,0,0,.45), rgba(0,0,0,.15) 40%, rgba(0,0,0,.55)); }
.photo blockquote { position: absolute; inset: 0; margin: 0;
                    display: flex; align-items: center; justify-content: center;
                    padding: 0 26mm; }
.photo blockquote p { margin: 0; font-family: "Liberation Sans", Arial, sans-serif;
                      font-weight: 700; font-size: 19pt; line-height: 1.22;
                      letter-spacing: .04em; text-align: center; text-transform: uppercase;
                      color: #fff; text-shadow: 0 1px 12px rgba(0,0,0,.5); }
.photo blockquote p.title { font-size: 26pt; letter-spacing: .08em;
                            border: 2pt solid #fff; padding: 10pt 16pt; display: inline-block; }

/* cover */
.cover { position: relative; width: 210mm; height: 297mm; overflow: hidden; background: #0c0f0d; }
.cover img { position: absolute; inset: 0; width: 100%; height: 100%;
             object-fit: cover; opacity: .55; }
.cover .wrap { position: absolute; inset: 0; display: flex; flex-direction: column;
               justify-content: center; padding: 0 22mm; color: #fff; }
.cover h1 { margin: 0; font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
            font-size: 58pt; line-height: .95; letter-spacing: .01em; text-transform: uppercase; }
.cover .edition { margin: 14mm 0 0; font-family: "Liberation Sans", Arial, sans-serif;
                  font-size: 9.5pt; letter-spacing: .28em; text-transform: uppercase; opacity: .85; }
.cover h2 { margin: 22mm 0 0; font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
            font-size: 21pt; line-height: 1.2; text-transform: uppercase; letter-spacing: .03em; }
.cover .author { margin: 16mm 0 0; font-family: "Liberation Sans", Arial, sans-serif;
                 font-size: 9.5pt; letter-spacing: .24em; text-transform: uppercase; opacity: .9; }

/* part pages */
.part { position: relative; width: 210mm; height: 297mm; background: #111; color: #fff;
        overflow: hidden; }
.part .inner { position: absolute; left: 24mm; right: 24mm; top: 50%; transform: translateY(-50%); }
.part h1 { margin: 0; font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
           font-size: 34pt; line-height: 1.1; letter-spacing: .04em; text-transform: uppercase; }
.part hr { width: 60mm; margin: 14mm 0; border: 0; border-top: 3px solid #fff; }

/* chapter / section openers */
.opener { position: relative; width: 210mm; height: 297mm; background: #111; color: #fff;
          overflow: hidden; }
.opener .inner { position: absolute; left: 24mm; right: 24mm; top: 50%; transform: translateY(-50%); }
.opener h2 { margin: 0; font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
             font-size: 27pt; line-height: 1.18; letter-spacing: .04em; text-transform: uppercase; }
.opener .kicker { margin: 0 0 8mm; font-family: "Liberation Sans", Arial, sans-serif;
                  font-size: 10pt; letter-spacing: .3em; text-transform: uppercase; opacity: .7; }
.opener hr { width: 60mm; margin: 12mm 0; border: 0; border-top: 3px solid #fff; }

/* prose */
.prose { padding: 66pt 78pt 78pt; }
.prose p { margin: 0 0 .95em; text-align: left; }
.prose p:first-child { margin-top: 0; }
.prose .resource { text-indent: -14pt; padding-left: 14pt; margin-bottom: 1.1em; }
.prose a { color: #1a5d3a; text-decoration: none; border-bottom: .5pt solid #bcd8c8;
           word-break: break-all; }
.section-title { margin: 0 0 20pt; padding-bottom: 8pt; border-bottom: 2pt solid #111;
                 font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
                 font-size: 19pt; letter-spacing: .06em; text-transform: uppercase; }
.toc { padding: 90pt 78pt; }
.toc h2 { margin: 0 0 22pt; font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
          font-size: 17pt; letter-spacing: .18em; text-transform: uppercase; }
.toc .part { width: auto; height: auto; background: none; color: #111; display: block;
             padding: 18pt 0 6pt;
             font-family: "Liberation Sans", Arial, sans-serif; font-weight: 700;
             font-size: 12.5pt; letter-spacing: .12em; text-transform: uppercase;
             border-top: 2pt solid #111; page-break-after: auto; }
.toc .chapter { margin: 0 0 2pt; padding-left: 14pt; }
.toc .plain { margin: 18pt 0 2pt; font-family: "Liberation Sans", Arial, sans-serif;
              font-weight: 700; font-size: 12.5pt; letter-spacing: .12em; text-transform: uppercase;
              border-top: 2pt solid #111; padding-top: 8pt; }
"""

URL = re.compile(r"https?://[^\s<]+")


def linkify(text: str) -> str:
    return URL.sub(lambda m: f'<a href="{m.group(0)}">{E(m.group(0))}</a>', E(text))


def figure(it: dict) -> str:
    img = f'<img src="images/{it["image"]}" alt="">'
    if not it["quote"]:
        return f'<section class="photo">{img}<div class="shade"></div></section>'
    return (f'<section class="photo">{img}<div class="shade"></div>'
            f'<blockquote><p>{E(it["quote"])}</p></blockquote></section>')


def render(items: list[dict]) -> str:
    body = []
    prose: list[str] = []
    resources = False

    def flush() -> None:
        nonlocal prose, resources
        if prose:
            cls = "prose resources" if resources else "prose"
            body.append(f'<section class="{cls}">' + "\n".join(prose) + "</section>")
        prose, resources = [], False

    # a section title that opens a photo page is set over that photo
    for i, it in enumerate(items[:-1]):
        nxt = items[i + 1]
        if it["kind"] == "section" and nxt["kind"] == "figure":
            if not nxt.get("quote"):
                nxt["quote"] = it["title"]
                it["kind"] = "skip"

    for it in items:
        kind = it["kind"]
        if kind == "skip":
            continue
        if kind == "prose":
            if resources and not it.get("resources"):
                flush()
            resources = it.get("resources", False)
            for para in it["paras"]:
                cls = ' class="resource"' if resources else ""
                body_text = para if not resources else linkify(para)
                prose.append(f"<p{cls}>{body_text}</p>" if resources else f"<p>{E(para)}</p>")
            continue
        flush()
        if kind == "cover":
            body.append(
                '<section class="cover">'
                f'<img src="images/{it["image"]}" alt="">'
                '<div class="wrap">'
                "<h1>Unplugging<br>from<br>Consumerism</h1>"
                '<p class="edition">Aeroaquaponic · Free eBook · Alpha Edition</p>'
                '<p class="author">Kirill Novik</p>'
                "</div></section>")
        elif kind == "epigraph":
            body.append(figure(it))
        elif kind == "contents":
            rows = []
            for level, text in it["rows"]:
                rows.append(f'<p class="{level}">{E(text)}</p>')
            body.append('<section class="toc"><h2>Contents</h2>' + "\n".join(rows) + "</section>")
        elif kind == "part":
            body.append(f'<section class="part"><div class="inner"><h1>{E(it["title"])}</h1><hr></div></section>')
        elif kind == "chapter":
            body.append('<section class="opener"><div class="inner"><p class="kicker">Chapter</p>'
                        f'<h2>{E(it["title"])}</h2><hr></div></section>')
        elif kind == "section":
            prose.append(f'<h2 class="section-title">{E(it["title"])}</h2>')
        elif kind == "figure":
            body.append(figure(it))
    flush()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aeroaquaponic — Unplugging from Consumerism</title>
<style>{CSS}</style>
</head>
<body>
{chr(10).join(body)}
</body>
</html>
"""


def main() -> None:
    html = render(build())
    (ROOT / "book.html").write_text(html, encoding="utf-8")
    print(f"book.html: {len(html) // 1024} KB")


if __name__ == "__main__":
    main()

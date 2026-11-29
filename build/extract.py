#!/usr/bin/env python3
"""Extract text + images from the source PDF.

Text: pdftotext -bbox-layout gives blocks (= paragraphs) with coordinates;
blocks are ordered by column (left/right) then top-to-bottom.

Images: pdfimages -j dumps the original JPEGs. They are re-encoded smaller but
never rotated, cropped or otherwise altered in content.
"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

PDF = Path(
    "/mnt/c/Users/nikit/OneDrive/Документы/_News/_AEROAQUAPONIC/"
    "_PROJECT ARCHERS/Stage 3. Knowledge spreading/"
    "Aeroaquaponic - Unplugging from Consumerism.pdf"
)
ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
RAW = ROOT / "build" / "raw"
MAX_W = 1600
QUALITY = 80

NS = {"h": "http://www.w3.org/1999/xhtml"}


def page_texts() -> list[dict]:
    xml = subprocess.run(
        ["pdftotext", "-bbox-layout", str(PDF), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    root = ET.fromstring(xml)
    pages = []
    for page in root.iter("{%s}page" % NS["h"]):
        width = float(page.get("width"))
        blocks = []
        for block in page.iter("{%s}block" % NS["h"]):
            lines = []
            for line in block.iter("{%s}line" % NS["h"]):
                words = [w.text or "" for w in line.iter("{%s}word" % NS["h"])]
                lines.append(" ".join(words).strip())
            text = ""
            for line in (l for l in lines if l):
                if text.endswith("-") and not text.endswith("--"):
                    text += line          # keep the hyphen, drop the line break
                else:
                    text = f"{text} {line}" if text else line
            blocks.append({
                "x": float(block.get("xMin")),
                "y": float(block.get("yMin")),
                "text": text.strip(),
            })
        mid = width / 2
        blocks.sort(key=lambda b: (0 if b["x"] < mid else 1, b["y"]))
        pages.append({"blocks": [b for b in blocks if b["text"]]})
    return pages


def page_images() -> dict[int, list[int]]:
    out = subprocess.run(
        ["pdfimages", "-list", str(PDF)], capture_output=True, text=True, check=True
    ).stdout.splitlines()[2:]
    per_page: dict[int, list[int]] = {}
    for line in out:
        parts = line.split()
        if len(parts) < 2:
            continue
        per_page.setdefault(int(parts[0]), []).append(int(parts[1]))
    return per_page


def extract_images(per_page: dict[int, list[int]]) -> dict[int, str]:
    RAW.mkdir(parents=True, exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    saved = {}
    for page in sorted(per_page):
        prefix = RAW / f"p{page:02d}"
        subprocess.run(
            ["pdfimages", "-j", "-f", str(page), "-l", str(page), str(PDF), str(prefix)],
            check=True, capture_output=True,
        )
        files = sorted(RAW.glob(f"p{page:02d}-*"))
        if not files:
            continue
        im = Image.open(files[0]).convert("RGB")
        if im.width > MAX_W:
            h = round(im.height * MAX_W / im.width)
            im = im.resize((MAX_W, h), Image.LANCZOS)
        name = f"p{page:02d}.jpg"
        im.save(IMAGES / name, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        saved[page] = name
    return saved


def main() -> None:
    pages = page_texts()
    imgs = extract_images(page_images())
    out = []
    for i, page in enumerate(pages, 1):
        paras = [b["text"] for b in page["blocks"]]
        text = " ".join(paras)
        out.append({
            "page": i,
            "paras": paras,
            "image": imgs.get(i),
            "chars": len(text),
            "upper": text.upper() == text and text.isascii(),
        })
    (ROOT / "build" / "pages.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"pages: {len(out)}, images: {len(imgs)}")
    for p in out:
        print(f"{p['page']:2d} img={p['image'] or '-':9s} n={p['chars']:4d} "
              f"upper={p['upper']} | {p['paras'][0][:70] if p['paras'] else ''}")


if __name__ == "__main__":
    sys.exit(main())

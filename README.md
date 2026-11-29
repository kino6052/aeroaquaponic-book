# Aeroaquaponic — Unplugging from Consumerism

A lighter, text-first edition of Kirill Novik's 53-page PDF book
(*Free eBook, Alpha Edition*).

| file | what it is |
| --- | --- |
| `book.md` | the whole text, extracted from the PDF's own text layer |
| `images/` | the book's photos, re-encoded smaller (content untouched) |
| `book.html` | reflowable HTML edition, A4 print layout |
| `book.pdf` | `book.html` rendered to PDF (48 pages, A4) |

Source: `Aeroaquaponic - Unplugging from Consumerism.pdf`
(OneDrive → Документы/\_News/\_AEROAQUAPONIC/\_PROJECT ARCHERS/Stage 3. Knowledge spreading),
40 MB — 53 pages, two columns of text alternating with full-page photos.

Result: 40 MB → 3.7 MB PDF, 3.5 MB of images, 60 KB of HTML.

## Rebuild

```sh
make          # extract → md → html → pdf
make html     # skip re-extraction
```

Needs `poppler-utils` (`pdftotext`, `pdfimages`), Python 3 with Pillow, and the
Playwright build of headless Chromium (path in `build/render.sh`, override with
`$CHROME`).

## How it was made

1. `build/extract.py` — `pdftotext -bbox-layout` gives text blocks (paragraphs)
   with coordinates, ordered by column; `pdfimages -j` gives the original
   JPEGs, resized to max 1600 px wide at q80.
2. `build/model.py` — one reading of the pages: cover, epigraph, contents,
   PART/CHAPTER openers, photo pages with their pull quote, prose, resource list.
   A sentence that runs over a page break stays one paragraph; a hyphen at a
   line end is kept and glued to the next line.
3. `build/md.py` → `book.md`; `build/page.py` → `book.html`;
   `build/render.sh` → `book.pdf`.

## Notes

- Text is from the PDF's text layer, so the original spelling and wording are
  kept, including the book's own slip in the resources list ("Part II" followed
  by "Chapter 1: Damaged Environment").
- Images are only re-encoded: no rotation, crop, or recolouring.
- The original PDF is not in this repository (40 MB).

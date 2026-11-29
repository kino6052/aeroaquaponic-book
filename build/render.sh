#!/bin/bash
# book.html -> book.pdf with the Playwright build of headless Chromium.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="${CHROME:-$HOME/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell}"
[ -x "$CHROME" ] || { echo "no chrome at $CHROME" >&2; exit 1; }
rm -f "$ROOT/book.pdf"
"$CHROME" --headless --no-sandbox --disable-gpu --hide-scrollbars \
  --no-pdf-header-footer --print-to-pdf-no-header \
  --print-to-pdf="$ROOT/book.pdf" "file://$ROOT/book.html" 2>&1 | grep -v -E 'Fontconfig|dbus|GPU' || true
ls -l "$ROOT/book.pdf"
pdfinfo "$ROOT/book.pdf" | grep -E 'Pages|Page size|File size'

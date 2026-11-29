PY := python3

all: build

build:
	$(PY) build/extract.py
	$(PY) build/md.py
	$(PY) build/page.py
	bash build/render.sh

html:
	$(PY) build/md.py
	$(PY) build/page.py

clean:
	rm -f book.pdf build/pages.json
	rm -rf build/raw

.PHONY: all build html clean

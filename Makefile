PY ?= .venv/bin/python

.PHONY: setup feed demo test clean

setup:
	python3 -m venv .venv
	.venv/bin/pip install -q --upgrade pip
	.venv/bin/pip install -q -r requirements.txt

feed:
	$(PY) make_feed.py

demo: feed
	$(PY) demo.py

test:
	$(PY) -m pytest -q

clean:
	rm -rf feed.csv feed.manifest.json .pytest_cache __pycache__ tests/__pycache__

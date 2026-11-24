.PHONY: test demo

test:
	.venv/bin/python -m pytest

demo:
	.venv/bin/uvicorn cloudops.main:app --reload

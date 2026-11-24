.PHONY: test demo

test:
	.venv/bin/python -m pytest

demo:
	PYTHONPATH=src .venv/bin/uvicorn cloudops.main:app --reload

ui:
	cd ui && npm run dev

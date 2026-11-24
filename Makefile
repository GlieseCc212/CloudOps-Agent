.PHONY: test demo

test:
	.venv/bin/python -m pytest

demo:
	PYTHONPATH=src .venv/bin/uvicorn cloudops.main:app --reload

ui:
	cd ui && npm run dev -- --host 127.0.0.1 --port 5176

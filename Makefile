.PHONY: install lint format typecheck test run docker-build docker-run screenshots

install:
	uv sync --group dev

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run pyright app tests evals

test:
	uv run pytest

run:
	uv run uvicorn app.main:app --reload

docker-build:
	docker build -t pydantic-ai-showcase .

docker-run:
	docker run --rm -p 8000:8000 --env-file .env pydantic-ai-showcase

# Needs the app running (`make run`) and a real OPENAI_API_KEY in .env.
screenshots:
	uv run --env-file .env --with playwright python scripts/capture_screenshots.py

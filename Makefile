.PHONY: install dev lint format test run docker-build docker-up docker-down clean keys

install:
	uv sync

dev:
	uv sync --all-extras

lint:
	uv run ruff check .

format:
	uv run ruff format .
	uv run ruff check --fix .

test:
	uv run pytest -v

run:
	uv run python -m oss_mcp.server

keys:
	uv run python scripts/generate_keys.py

docker-build:
	docker build -t oss-mcp .

docker-up:
	docker compose up -d

docker-down:
	docker compose down

clean:
	rm -rf .venv __pycache__ .pytest_cache .ruff_cache *.egg-info dist build
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

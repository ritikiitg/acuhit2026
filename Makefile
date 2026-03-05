.PHONY: install test lint type-check run-api run-dashboard run-pipeline docker-up docker-down clean

# ============================================================================
# ICTS — Makefile
# ============================================================================

install:
	poetry install
	poetry run python -m spacy download en_core_web_sm

test:
	poetry run pytest tests/ -v --tb=short

test-unit:
	poetry run pytest tests/unit/ -v --tb=short

test-integration:
	poetry run pytest tests/integration/ -v --tb=short -m integration

test-cov:
	poetry run pytest --cov=src/icts --cov-report=term-missing --cov-report=html

lint:
	poetry run ruff check src/ tests/

lint-fix:
	poetry run ruff check --fix src/ tests/

type-check:
	poetry run mypy src/icts/

run-api:
	poetry run uvicorn icts.api.app:create_app --factory --host 0.0.0.0 --port 8000 --reload

run-dashboard:
	poetry run streamlit run src/icts/dashboard/app.py

run-pipeline:
	poetry run python run_pipeline.py --synthetic

docker-up:
	docker-compose up --build -d

docker-down:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +
	rm -rf htmlcov .coverage dist build *.egg-info

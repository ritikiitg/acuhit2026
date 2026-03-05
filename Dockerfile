# ============================================================================
# ICTS — Multi-stage Docker build
# ============================================================================
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install poetry==1.8.2 && \
    poetry config virtualenvs.create false

# Copy dependency files first (cache layer)
COPY pyproject.toml poetry.lock* ./
RUN poetry install --no-interaction --no-ansi --without dev || \
    poetry install --no-interaction --no-ansi --without dev --no-root

# Copy source code
COPY src/ src/
COPY run_pipeline.py .
COPY .env.example .env

# Install the package
RUN poetry install --no-interaction --no-ansi --without dev

# ---- API target ----
FROM base AS api
EXPOSE 8000
CMD ["uvicorn", "icts.api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

# ---- Dashboard target ----
FROM base AS dashboard
EXPOSE 8501
CMD ["streamlit", "run", "src/icts/dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]

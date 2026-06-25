FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/app/.cache/huggingface

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "aiogram>=3.13" \
    "openai>=1.40" \
    "qdrant-client>=1.11" \
    "sentence-transformers>=3.0" \
    "pydantic-settings>=2.4"

COPY . .

# Default: run the bot. Override with `python -m scripts.ingest` to build the index.
CMD ["python", "-m", "src.bot.main"]

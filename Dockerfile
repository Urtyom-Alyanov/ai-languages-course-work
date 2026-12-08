FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_SYNC=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Зависимости (без dev и без GUI)
COPY pyproject.toml uv.lock .python-version ./
COPY packages/core packages/core
COPY packages/bot packages/bot
COPY packages/gui/pyproject.toml packages/gui/pyproject.toml
RUN mkdir -p packages/gui/src/student_perf_gui && printf '' > packages/gui/src/student_perf_gui/__init__.py
RUN uv sync --frozen --no-dev --package student-perf-bot

# Данные и обучение модели при сборке (датасет маленький)
COPY data/raw data/raw
RUN uv run --no-sync --package student-perf-core student-perf-train

# BOT_TOKEN передаётся через переменную окружения / .env
CMD ["/app/.venv/bin/student-perf-bot"]

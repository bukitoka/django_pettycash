# syntax=docker/dockerfile:1
FROM python:3.14-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH
WORKDIR /app
# Runtime library for mysqlclient.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libmariadb3 \
    && rm -rf /var/lib/apt/lists/*

# Compilers and headers, only needed to build mysqlclient.
FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential pkg-config default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml uv.lock ./

# Development: includes ruff and ty; source code is mounted by docker compose.
FROM build AS dev
RUN uv sync --locked --group mysql

FROM build AS prod-deps
RUN uv sync --locked --no-dev --group mysql

# Production: runtime dependencies only, non-root, static files collected.
FROM base AS prod
COPY --from=prod-deps /opt/venv /opt/venv
COPY src/ ./
RUN SECRET_KEY=collectstatic-only python manage.py collectstatic --noinput \
    && useradd --system --create-home app \
    && mkdir -p media-root && chown app media-root
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')"
CMD ["daphne", "--bind", "0.0.0.0", "--port", "8000", "--proxy-headers", "django_pettycash.asgi:application"]

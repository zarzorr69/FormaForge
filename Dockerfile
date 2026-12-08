FROM node:24.11.1-alpine3.22 AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.9.9 AS uv
FROM python:3.13.9-slim-bookworm
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY backend/ ./
COPY --from=frontend /build/dist /app/frontend/dist
RUN useradd --uid 10001 --create-home formaforge && mkdir /data && chown formaforge:formaforge /data
USER formaforge
ENV FF_DATA_DIR=/data FF_STATIC_DIR=/app/frontend/dist PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
EXPOSE 7865
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 CMD ["/app/backend/.venv/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7865/api/health', timeout=3)"]
CMD ["/app/backend/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7865", "--workers", "1", "--no-server-header"]

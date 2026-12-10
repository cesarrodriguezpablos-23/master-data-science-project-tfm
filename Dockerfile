FROM python:3.12.10-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

COPY requirements-docker.txt .

RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install -r requirements-docker.txt \
    && /opt/venv/bin/pip check

FROM python:3.12.10-slim AS runtime

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    HOME=/home/smartrecruit

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 smartrecruit \
    && useradd --uid 10001 --gid 10001 --create-home smartrecruit

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

COPY --chown=10001:10001 . .

RUN mkdir -p data/bronze data/silver data/gold data/recruitment models logs reports/monitoring reports/orchestration \
    && chown -R 10001:10001 /app

USER smartrecruit

EXPOSE 8510

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8510/_stcore/health', timeout=5)"]

CMD ["python", "-m", "streamlit", "run", "app/dashboard.py", "--server.address=0.0.0.0", "--server.port=8510", "--server.headless=true"]

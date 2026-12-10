# ---- Stage 1: сборка окружения и обучение модели ----
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=60 PIP_RETRIES=10
ARG PIP_INDEX_URL=https://pypi.org/simple
WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Сначала зависимости (слой кэшируется, пока requirements.txt не менялся)
COPY requirements.txt .
RUN pip install -r requirements.txt

# Затем обучение модели
COPY train.py .
RUN python train.py --output /build/model/model.joblib

# ---- Stage 2: минимальный runtime-образ ----
FROM python:3.12-slim AS runtime

ARG APP_VERSION=dev
ARG VCS_REF=unknown

LABEL org.opencontainers.image.title="devops-project" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}"

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_VERSION=${APP_VERSION} \
    MODEL_PATH=/app/model/model.joblib

# Непривилегированный пользователь (принцип наименьших привилегий)
RUN groupadd --system app && useradd --system --gid app --no-create-home app

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /build/model/model.joblib /app/model/model.joblib
COPY app/ /app/app/

USER app
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"

# exec-форма: uvicorn становится PID 1 и корректно получает SIGTERM
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
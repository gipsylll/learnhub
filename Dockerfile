ARG PYTHON_VERSION=3.11
ARG APP_HOME=/app
ARG VIRTUAL_ENV_PATH=/opt/venv

FROM python:${PYTHON_VERSION}-slim AS builder
WORKDIR ${APP_HOME}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh \
    && mv /root/.local/bin/uv /usr/local/bin/uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --python /usr/local/bin/python3

FROM python:${PYTHON_VERSION}-slim AS runtime
ARG APP_HOME=/app
ARG VIRTUAL_ENV_PATH=/opt/venv
WORKDIR ${APP_HOME}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=apps.settings \
    VIRTUAL_ENV=${VIRTUAL_ENV_PATH} \
    PATH="${VIRTUAL_ENV_PATH}/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p "${VIRTUAL_ENV_PATH}"

COPY --from=builder /.venv/ ${VIRTUAL_ENV_PATH}/
COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
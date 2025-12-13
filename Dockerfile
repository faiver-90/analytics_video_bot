#FROM python:3.12-slim-bookworm
#
#ENV PYTHONDONTWRITEBYTECODE=1 \
#    PYTHONUNBUFFERED=1 \
#    PIP_DISABLE_PIP_VERSION_CHECK=1 \
#    POETRY_VERSION=2.0.1 \
#    POETRY_NO_INTERACTION=1 \
#    POETRY_VIRTUALENVS_CREATE=false
#
#WORKDIR /app
#
#RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"
#
#COPY pyproject.toml poetry.lock ./
#
## Только основные зависимости (без dev-групп)
#RUN poetry install --no-ansi --no-root --only main
#
#COPY app ./app
#COPY migrations ./migrations
#
#CMD ["python", "-m", "app.bot"]
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=2.0.1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

COPY pyproject.toml poetry.lock ./
RUN poetry install --no-ansi --no-root --only main

COPY app ./app
COPY migrations ./migrations

CMD ["python", "-m", "app.bot"]

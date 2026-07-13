FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN addgroup --system wanted && adduser --system --ingroup wanted wanted

COPY pyproject.toml README.md ./
COPY src ./src
COPY alembic.ini ./
COPY migrations ./migrations

RUN python -m pip install --no-cache-dir --upgrade pip \
  && python -m pip install --no-cache-dir .

USER wanted

CMD ["celery", "-A", "wanted.workers.celery_app.celery_app", "worker", "--loglevel=INFO"]

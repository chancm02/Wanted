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
EXPOSE 8000

CMD ["uvicorn", "wanted.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

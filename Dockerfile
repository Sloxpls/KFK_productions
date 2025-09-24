FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN apt-get update && apt-get install -y build-essential --no-install-recommends \
    && pip install --upgrade pip \
    && pip install -r requirements.txt \
    && apt-get remove -y build-essential \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

COPY . /app

# Collect static (this will pick up frontend/dist if you placed the built files there)
RUN python manage.py collectstatic --noinput

# Run migrations (SQLite used by default)
RUN python manage.py migrate --noinput

EXPOSE 8000
CMD ["gunicorn", "musicsite.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]

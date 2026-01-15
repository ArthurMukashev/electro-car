FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r requirements.txt

RUN python3 manage.py collectstatic --noinput
RUN python3 manage.py loaddata products

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "electrocar.wsgi:application"]

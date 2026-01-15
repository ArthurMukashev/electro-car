FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm - rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

CMD ["python3", "main.py"]

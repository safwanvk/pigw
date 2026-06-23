# Base Dockerfile for pigw backend (Django + Celery)
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app/backend

# Install system deps
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    pkg-config \
    netcat-openbsd \
    libcairo2 \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libgdk-pixbuf-2.0-0 \
    libharfbuzz0b \
    libffi-dev \
    libxml2 \
    libxslt1.1 \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

# Install Python tooling
RUN pip install uvicorn[standard]
RUN python -m pip install --upgrade pip setuptools wheel

# Copy requirements & install
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Expose port
EXPOSE 8000

# Copy entrypoint
COPY docker-entrypoint.sh /app/backend/docker-entrypoint.sh
RUN sed -i 's/\r$//' /app/backend/docker-entrypoint.sh

ENTRYPOINT ["sh", "/app/backend/docker-entrypoint.sh"]
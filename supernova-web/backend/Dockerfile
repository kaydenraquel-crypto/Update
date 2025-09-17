FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System deps (optional: psycopg2 build is not needed if using binary)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY supernova-web/backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy backend code
COPY supernova-web/backend /app/supernova-web/backend

WORKDIR /app/supernova-web/backend

EXPOSE 8000

CMD ["uvicorn", "enhanced_ai_service:app", "--host", "0.0.0.0", "--port", "8000"]


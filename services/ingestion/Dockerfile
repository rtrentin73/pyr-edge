FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directory for GeoIP database
RUN mkdir -p /data

# Run as non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app /data
USER appuser

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV GCP_PROJECT_ID=""
ENV PUBSUB_SUBSCRIPTION_PREFIX="flow-logs"
ENV BIGQUERY_DATASET="network_flows"
ENV BIGQUERY_TABLE="flows"
ENV GEOIP_DB_PATH="/data/GeoLite2-City.mmdb"

CMD ["python", "main.py"]

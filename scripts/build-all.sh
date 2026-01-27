#!/bin/bash
# Build all container images

set -e

PROJECT_ID=${GCP_PROJECT_ID:-"your-project-id"}

echo "Building all Pyr-Edge container images"
echo "Project: $PROJECT_ID"

# Configure Docker for GCR
gcloud auth configure-docker gcr.io

# Build ingestion service
echo "Building ingestion service..."
cd services/ingestion
docker build -t gcr.io/$PROJECT_ID/pyr-edge-ingestion:latest .
docker push gcr.io/$PROJECT_ID/pyr-edge-ingestion:latest
cd ../..

# Build API service
echo "Building API service..."
cd services/api
docker build -t gcr.io/$PROJECT_ID/pyr-edge-api:latest .
docker push gcr.io/$PROJECT_ID/pyr-edge-api:latest
cd ../..

# Build frontend
echo "Building frontend..."
cd frontend/pyr-edge-ui
docker build -t gcr.io/$PROJECT_ID/pyr-edge-frontend:latest .
docker push gcr.io/$PROJECT_ID/pyr-edge-frontend:latest
cd ../..

echo "All images built and pushed successfully!"

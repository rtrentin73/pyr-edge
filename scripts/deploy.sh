#!/bin/bash
# Deployment script for pyr-edge

set -e

PROJECT_ID=${GCP_PROJECT_ID:-"your-project-id"}
REGION=${GCP_REGION:-"us-central1"}
CLUSTER_NAME="pyr-edge-cluster"

echo "Deploying Pyr-Edge to GKE"
echo "Project: $PROJECT_ID"
echo "Region: $REGION"

# Set project
gcloud config set project $PROJECT_ID

# Get GKE credentials
echo "Getting GKE credentials..."
gcloud container clusters get-credentials $CLUSTER_NAME --region=$REGION

# Apply Kubernetes manifests
echo "Applying Kubernetes manifests..."
kubectl apply -f infrastructure/k8s/namespace.yaml
kubectl apply -f infrastructure/k8s/serviceaccount.yaml

# Create secrets (if not exists)
echo "Creating secrets..."
kubectl create secret generic api-secrets \
  --from-literal=anthropic-api-key=$ANTHROPIC_API_KEY \
  --namespace=pyr-edge \
  --dry-run=client -o yaml | kubectl apply -f -

# Deploy services
echo "Deploying services..."
envsubst < infrastructure/k8s/ingestion-deployment.yaml | kubectl apply -f -
envsubst < infrastructure/k8s/api-deployment.yaml | kubectl apply -f -
envsubst < infrastructure/k8s/frontend-deployment.yaml | kubectl apply -f -
envsubst < infrastructure/k8s/ingress.yaml | kubectl apply -f -

# Wait for deployments
echo "Waiting for deployments..."
kubectl rollout status deployment/ingestion-service -n pyr-edge
kubectl rollout status deployment/api-service -n pyr-edge
kubectl rollout status deployment/frontend -n pyr-edge

echo "Deployment complete!"
echo "Run 'kubectl get services -n pyr-edge' to see service endpoints"

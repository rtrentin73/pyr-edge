#!/bin/bash
# Setup GCP infrastructure for Pyr-Edge

set -e

PROJECT_ID=${GCP_PROJECT_ID:-"your-project-id"}
REGION=${GCP_REGION:-"us-central1"}
ZONE=${GCP_ZONE:-"us-central1-a"}
CLUSTER_NAME="pyr-edge-cluster"

echo "Setting up GCP infrastructure for Pyr-Edge"
echo "Project: $PROJECT_ID"
echo "Region: $REGION"

# Set project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "Enabling required APIs..."
gcloud services enable \
  container.googleapis.com \
  compute.googleapis.com \
  bigquery.googleapis.com \
  pubsub.googleapis.com \
  aiplatform.googleapis.com \
  cloudbuild.googleapis.com \
  cloudresourcemanager.googleapis.com \
  iam.googleapis.com

# Create GKE cluster
echo "Creating GKE cluster..."
gcloud container clusters create $CLUSTER_NAME \
  --region=$REGION \
  --num-nodes=3 \
  --machine-type=n1-standard-2 \
  --enable-autoscaling \
  --min-nodes=3 \
  --max-nodes=10 \
  --enable-autorepair \
  --enable-autoupgrade \
  --workload-pool=$PROJECT_ID.svc.id.goog \
  --enable-ip-alias \
  --network=default \
  --subnetwork=default \
  --addons=HorizontalPodAutoscaling,HttpLoadBalancing,GcePersistentDiskCsiDriver \
  --logging=SYSTEM,WORKLOAD \
  --monitoring=SYSTEM

# Create service account
echo "Creating service account..."
gcloud iam service-accounts create pyr-edge-sa \
  --display-name="Pyr-Edge Service Account" || echo "Service account already exists"

# Grant permissions
echo "Granting IAM permissions..."
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:pyr-edge-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataEditor"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:pyr-edge-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/bigquery.jobUser"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:pyr-edge-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/pubsub.subscriber"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:pyr-edge-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.objectViewer"

# Setup Workload Identity
echo "Setting up Workload Identity..."
gcloud iam service-accounts add-iam-policy-binding \
  pyr-edge-sa@$PROJECT_ID.iam.gserviceaccount.com \
  --role roles/iam.workloadIdentityUser \
  --member "serviceAccount:$PROJECT_ID.svc.id.goog[pyr-edge/pyr-edge-sa]"

# Create Pub/Sub topics
echo "Creating Pub/Sub topics..."
gcloud pubsub topics create flow-logs-aws || echo "Topic already exists"
gcloud pubsub topics create flow-logs-azure || echo "Topic already exists"
gcloud pubsub topics create flow-logs-gcp || echo "Topic already exists"

# Create Pub/Sub subscriptions
echo "Creating Pub/Sub subscriptions..."
gcloud pubsub subscriptions create flow-logs-aws \
  --topic=flow-logs-aws \
  --ack-deadline=60 || echo "Subscription already exists"

gcloud pubsub subscriptions create flow-logs-azure \
  --topic=flow-logs-azure \
  --ack-deadline=60 || echo "Subscription already exists"

gcloud pubsub subscriptions create flow-logs-gcp \
  --topic=flow-logs-gcp \
  --ack-deadline=60 || echo "Subscription already exists"

# Setup BigQuery
echo "Setting up BigQuery..."
cd infrastructure/bigquery
./setup.sh
cd ../..

# Reserve static IP
echo "Reserving static IP for ingress..."
gcloud compute addresses create pyr-edge-ip --global || echo "IP already reserved"

echo "GCP infrastructure setup complete!"
echo "Cluster: $CLUSTER_NAME"
echo "Next steps:"
echo "1. Build and push container images: ./scripts/build-all.sh"
echo "2. Deploy services: ./scripts/deploy.sh"

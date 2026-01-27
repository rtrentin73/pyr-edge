# Pyr-Edge Deployment Guide

Complete guide for deploying Pyr-Edge to Google Cloud Platform with GitHub Actions.

## Prerequisites

- GCP account with billing enabled
- GitHub account
- Anthropic API key for Claude
- `gcloud` CLI installed locally (for initial setup)

## Architecture Overview

Pyr-Edge consists of:
- **Ingestion Service**: Consumes flow logs from Pub/Sub, normalizes, enriches, and stores in BigQuery
- **API Service**: FastAPI backend providing REST and WebSocket endpoints
- **Frontend**: Svelte SPA for visualization and interaction
- **BigQuery**: Data warehouse for flow storage and analytics
- **Pub/Sub**: Message queue for flow ingestion
- **GKE**: Kubernetes cluster hosting all services

## Step 1: Fork and Clone Repository

```bash
# Fork the repository on GitHub, then clone
git clone https://github.com/YOUR_USERNAME/pyr-edge.git
cd pyr-edge
```

## Step 2: Configure GitHub Secrets

### Create GCP Service Account

```bash
export PROJECT_ID="your-gcp-project-id"

# Create service account for GitHub Actions
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions" \
  --project=$PROJECT_ID

# Grant required permissions
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/container.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountUser"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/compute.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/bigquery.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/pubsub.admin"

# Create key
gcloud iam service-accounts keys create github-actions-key.json \
  --iam-account=github-actions@$PROJECT_ID.iam.gserviceaccount.com

# Display the key (you'll copy this to GitHub)
cat github-actions-key.json
```

### Add Secrets to GitHub

Go to your repository: **Settings** → **Secrets and variables** → **Actions**

Add these secrets:

| Secret Name | Value | Description |
|-------------|-------|-------------|
| `GCP_PROJECT_ID` | `your-project-id` | Your GCP project ID |
| `GCP_SA_KEY` | Contents of `github-actions-key.json` | Service account key (entire JSON) |
| `ANTHROPIC_API_KEY` | `sk-ant-...` | Your Anthropic Claude API key |

## Step 3: Deploy Infrastructure

### Option A: Using GitHub Actions (Recommended)

1. Go to **Actions** tab in your GitHub repository
2. Select **"Setup GCP Infrastructure"** workflow
3. Click **"Run workflow"**
4. Select branch: `main`
5. Choose action: `create`
6. Click **"Run workflow"**

Wait 10-15 minutes for infrastructure creation.

### Option B: Using Local Script

```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"

./scripts/setup-gcp.sh
```

## Step 4: Deploy Application

### Automatic Deployment

Push to main branch to trigger automatic build and deployment:

```bash
git add .
git commit -m "Initial deployment"
git push origin main
```

This triggers the **Build and Deploy** workflow which:
1. Builds Docker images for all services
2. Pushes images to Google Container Registry
3. Deploys to GKE
4. Waits for rollout completion

### Manual Deployment

1. Go to **Actions** tab
2. Select **"Build and Deploy to GKE"** workflow
3. Click **"Run workflow"**
4. Select branch and run

## Step 5: Configure Flow Log Sources

Follow the detailed guide in [docs/flow-log-setup.md](./flow-log-setup.md) to configure flow logs from:
- AWS VPC Flow Logs
- Azure VNet Flow Logs
- GCP VPC Flow Logs

Quick test:

```bash
# Publish test message
gcloud pubsub topics publish flow-logs-gcp --message '{
  "jsonPayload": {
    "connection": {"src_ip": "10.0.0.1", "dest_ip": "10.0.0.2", "src_port": 443, "dest_port": 52314, "protocol": 6},
    "packets_sent": 10,
    "bytes_sent": 5000
  },
  "timestamp": "2024-01-01T00:00:00.000Z"
}'
```

## Step 6: Access the Application

### Get External IP

```bash
# Get frontend LoadBalancer IP
kubectl get service frontend -n pyr-edge

# Get Ingress IP (if using Ingress)
kubectl get ingress pyr-edge-ingress -n pyr-edge
```

### Access Dashboard

Open browser to: `http://EXTERNAL_IP`

The dashboard provides:
- Real-time flow statistics
- Top talkers visualization
- Protocol breakdown
- Anomaly detection alerts
- AI-powered natural language queries

## Step 7: Configure DNS (Optional)

### Reserve Static IP

Already done by setup script. Get the IP:

```bash
gcloud compute addresses describe pyr-edge-ip --global --format="get(address)"
```

### Configure DNS

Add DNS A record:
- **Name**: `pyr-edge.yourdomain.com`
- **Type**: A
- **Value**: Static IP address

### Update Ingress

Edit `infrastructure/k8s/ingress.yaml`:

```yaml
spec:
  rules:
  - host: pyr-edge.yourdomain.com  # Update this
```

Apply changes:

```bash
kubectl apply -f infrastructure/k8s/ingress.yaml
```

### Enable HTTPS

The ingress configuration includes a ManagedCertificate. Google will automatically provision SSL certificate once DNS propagates (takes 15-60 minutes).

Check certificate status:

```bash
kubectl describe managedcertificate pyr-edge-cert -n pyr-edge
```

## Verification

### Check All Services are Running

```bash
kubectl get all -n pyr-edge
```

Expected output:
```
NAME                                      READY   STATUS    RESTARTS   AGE
pod/api-service-xxx                       1/1     Running   0          5m
pod/ingestion-service-xxx                 1/1     Running   0          5m
pod/frontend-xxx                          1/1     Running   0          5m

NAME                          TYPE           EXTERNAL-IP
service/api-service           ClusterIP      10.x.x.x
service/ingestion-service     ClusterIP      10.x.x.x
service/frontend              LoadBalancer   34.x.x.x
```

### Check Logs

```bash
# Ingestion service
kubectl logs -n pyr-edge -l app=ingestion-service --tail=50

# API service
kubectl logs -n pyr-edge -l app=api-service --tail=50

# Frontend
kubectl logs -n pyr-edge -l app=frontend --tail=50
```

### Test API

```bash
FRONTEND_IP=$(kubectl get service frontend -n pyr-edge -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

# Health check
curl http://$FRONTEND_IP/api/v1/health

# Get statistics
curl http://$FRONTEND_IP/api/v1/stats/summary
```

### Query BigQuery

```bash
# Check flow count
bq query --use_legacy_sql=false \
  'SELECT COUNT(*) as count FROM `'$PROJECT_ID'.network_flows.flows`'

# View recent flows
bq query --use_legacy_sql=false \
  'SELECT * FROM `'$PROJECT_ID'.network_flows.flows` ORDER BY timestamp DESC LIMIT 10'
```

## Monitoring

### Cloud Console

Monitor your deployment:
- **GKE Workloads**: https://console.cloud.google.com/kubernetes/workload
- **Cloud Logging**: https://console.cloud.google.com/logs
- **Cloud Monitoring**: https://console.cloud.google.com/monitoring
- **BigQuery**: https://console.cloud.google.com/bigquery

### Kubernetes Dashboard

```bash
# Install metrics server (if not installed)
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# View resource usage
kubectl top pods -n pyr-edge
kubectl top nodes
```

### Set Up Alerts

Create alerts in Cloud Monitoring for:
- High error rates
- Service downtime
- High latency
- BigQuery streaming insert failures
- Pub/Sub subscription backlog

## Scaling

### Manual Scaling

```bash
# Scale ingestion service
kubectl scale deployment ingestion-service -n pyr-edge --replicas=5

# Scale API service
kubectl scale deployment api-service -n pyr-edge --replicas=5
```

### Horizontal Pod Autoscaling

```bash
# Enable HPA for API service
kubectl autoscale deployment api-service -n pyr-edge \
  --cpu-percent=70 \
  --min=3 \
  --max=10

# Check HPA status
kubectl get hpa -n pyr-edge
```

### Cluster Autoscaling

Already enabled during setup. GKE will automatically add/remove nodes based on demand.

## Upgrades

### Update Application

1. Make code changes
2. Commit and push to main branch
3. GitHub Actions automatically builds and deploys

### Update Infrastructure

1. Modify Kubernetes manifests
2. Apply changes:

```bash
kubectl apply -f infrastructure/k8s/
```

### Rollback Deployment

```bash
# Check deployment history
kubectl rollout history deployment/api-service -n pyr-edge

# Rollback to previous version
kubectl rollout undo deployment/api-service -n pyr-edge

# Rollback to specific revision
kubectl rollout undo deployment/api-service -n pyr-edge --to-revision=2
```

## Backup and Recovery

### BigQuery

Enable BigQuery table snapshots:

```bash
bq mk --table \
  --snapshot \
  --expiration 2592000 \
  $PROJECT_ID:network_flows.flows_snapshot \
  $PROJECT_ID:network_flows.flows
```

### Kubernetes Configurations

Backup configurations:

```bash
kubectl get all -n pyr-edge -o yaml > pyr-edge-backup.yaml
```

## Cost Optimization

### Monitor Costs

```bash
# View BigQuery costs
gcloud billing accounts list
gcloud billing projects link $PROJECT_ID --billing-account=BILLING_ACCOUNT_ID

# Use Cloud Console Billing page for detailed breakdown
```

### Optimize BigQuery

- Use table partitioning (already configured)
- Set table expiration:

```bash
bq update --time_partitioning_expiration=7776000 \
  $PROJECT_ID:network_flows.flows  # 90 days
```

### Use Preemptible Nodes

For non-critical workloads, use preemptible nodes:

```bash
gcloud container node-pools create preemptible-pool \
  --cluster=pyr-edge-cluster \
  --region=us-central1 \
  --machine-type=n1-standard-2 \
  --preemptible \
  --num-nodes=3 \
  --enable-autoscaling \
  --min-nodes=0 \
  --max-nodes=5
```

## Troubleshooting

### Pods not starting

```bash
kubectl describe pod POD_NAME -n pyr-edge
kubectl logs POD_NAME -n pyr-edge
```

Common issues:
- Image pull errors: Check GCR permissions
- Secrets not found: Recreate secrets
- Resource constraints: Check node capacity

### No flows appearing

1. Check Pub/Sub has messages
2. Verify ingestion service logs
3. Check BigQuery for data
4. Verify service account permissions

### High latency

1. Scale up services
2. Check resource utilization
3. Optimize BigQuery queries
4. Increase node pool size

### Access denied errors

Verify service account permissions:

```bash
gcloud projects get-iam-policy $PROJECT_ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:serviceAccount:pyr-edge-sa@*"
```

## Cleanup

### Delete Application Only

```bash
kubectl delete namespace pyr-edge
```

### Delete All Infrastructure

**Warning**: This deletes everything!

```bash
# Using GitHub Actions
# Go to Actions → Setup GCP Infrastructure → Run workflow → Select "destroy"

# Or manually:
gcloud container clusters delete pyr-edge-cluster --region=us-central1
gcloud compute addresses delete pyr-edge-ip --global
bq rm -r -f $PROJECT_ID:network_flows
gcloud pubsub subscriptions delete flow-logs-aws
gcloud pubsub subscriptions delete flow-logs-azure
gcloud pubsub subscriptions delete flow-logs-gcp
gcloud pubsub topics delete flow-logs-aws
gcloud pubsub topics delete flow-logs-azure
gcloud pubsub topics delete flow-logs-gcp
```

## Next Steps

- Configure flow log sources from your cloud providers
- Set up alerting rules
- Customize the dashboard
- Train ML models for better anomaly detection
- Integrate with your security tools
- Add custom traffic classification rules

For questions or issues, please open a GitHub issue.

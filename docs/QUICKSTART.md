# Pyr-Edge Quick Start Guide

Get Pyr-Edge up and running in 30 minutes.

## Prerequisites

- GCP account with billing
- GitHub account
- Anthropic API key ([get one here](https://console.anthropic.com/))

## 1. Fork Repository (2 minutes)

1. Go to https://github.com/YOUR_REPO/pyr-edge
2. Click **Fork** in the top right
3. Clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/pyr-edge.git
cd pyr-edge
```

## 2. Create GCP Service Account (5 minutes)

```bash
# Set your project
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Run the quickstart script
cat > create-sa.sh << 'EOF'
#!/bin/bash
PROJECT_ID=$1

# Create service account
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions" \
  --project=$PROJECT_ID

# Grant permissions (combined for speed)
for role in roles/container.admin roles/storage.admin roles/iam.serviceAccountUser \
            roles/compute.admin roles/bigquery.admin roles/pubsub.admin; do
  gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
    --role=$role
done

# Create key
gcloud iam service-accounts keys create github-actions-key.json \
  --iam-account=github-actions@$PROJECT_ID.iam.gserviceaccount.com

echo "✓ Service account created!"
echo "Copy contents of github-actions-key.json to GitHub secrets"
EOF

chmod +x create-sa.sh
./create-sa.sh $PROJECT_ID
```

## 3. Configure GitHub Secrets (3 minutes)

Go to your forked repository: **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

Add three secrets:

| Name | Value | Where to get it |
|------|-------|-----------------|
| `GCP_PROJECT_ID` | your-project-id | From GCP Console |
| `GCP_SA_KEY` | `cat github-actions-key.json` | Copy entire JSON |
| `ANTHROPIC_API_KEY` | sk-ant-api03-... | From Anthropic Console |

## 4. Deploy Infrastructure (15 minutes)

1. Go to **Actions** tab in your GitHub repo
2. Click **Setup GCP Infrastructure**
3. Click **Run workflow** dropdown
4. Select `main` branch
5. Choose action: **create**
6. Click green **Run workflow** button

Wait ~15 minutes. The workflow will:
- Create GKE cluster
- Set up BigQuery
- Create Pub/Sub topics
- Configure IAM permissions
- Reserve static IP

## 5. Deploy Application (5 minutes)

Application deploys automatically after infrastructure is ready!

Or manually trigger:

1. Go to **Actions** tab
2. Click **Build and Deploy to GKE**
3. Click **Run workflow**
4. Select `main` branch
5. Click **Run workflow**

Wait ~5 minutes for build and deployment.

## 6. Access Dashboard (1 minute)

Get the external IP:

```bash
# Get credentials
gcloud container clusters get-credentials pyr-edge-cluster \
  --region=us-central1 \
  --project=$PROJECT_ID

# Get frontend IP
kubectl get service frontend -n pyr-edge
```

Open browser to: **http://EXTERNAL_IP**

You should see the Pyr-Edge dashboard!

## 7. Send Test Data (2 minutes)

```bash
# Send test flow log
gcloud pubsub topics publish flow-logs-gcp \
  --project=$PROJECT_ID \
  --message '{
    "jsonPayload": {
      "connection": {
        "src_ip": "10.0.0.1",
        "dest_ip": "8.8.8.8",
        "src_port": 54321,
        "dest_port": 443,
        "protocol": 6
      },
      "packets_sent": 100,
      "bytes_sent": 50000,
      "vpc": {
        "vpc_name": "default",
        "project_id": "'$PROJECT_ID'"
      },
      "reporter": "SRC"
    },
    "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"
  }'

# Check it arrived in BigQuery
bq query --use_legacy_sql=false \
  'SELECT * FROM `'$PROJECT_ID'.network_flows.flows`
   ORDER BY timestamp DESC LIMIT 1'
```

## 8. Try AI Query

In the dashboard:

1. Click **AI Query** in navigation
2. Try: "Show me all traffic in the last hour"
3. See AI-generated SQL and results!

## Next Steps

### Configure Real Flow Sources

Follow [docs/flow-log-setup.md](./flow-log-setup.md) to send real VPC flow logs from:
- ☁️ AWS VPC Flow Logs
- ☁️ Azure VNet Flow Logs
- ☁️ GCP VPC Flow Logs

### Explore Features

- **Dashboard**: Real-time metrics and visualizations
- **Flows**: Search and filter flow logs
- **Anomalies**: AI-detected unusual patterns
- **AI Query**: Ask questions in natural language

### Customize

- Add custom dashboards
- Configure alerting
- Tune anomaly detection
- Add traffic classification rules

## Troubleshooting

### Infrastructure workflow failed

Check:
- GCP project has billing enabled
- Service account has correct permissions
- No resource quota limits

### Deployment failed

Check:
- Infrastructure workflow completed successfully
- All secrets are set correctly
- Docker images built successfully

### No dashboard access

Check:
- Frontend service has external IP
- Firewall rules allow traffic
- Wait 2-3 minutes for LoadBalancer provisioning

### No data showing

Check:
- Test message was published successfully
- Ingestion service is running: `kubectl get pods -n pyr-edge`
- Check ingestion logs: `kubectl logs -n pyr-edge -l app=ingestion-service`

## Cost Estimate

Approximate monthly costs (us-central1):

| Service | Usage | Cost |
|---------|-------|------|
| GKE (3 nodes) | n1-standard-2 | ~$150 |
| BigQuery | 100GB stored, 1TB processed | ~$30 |
| Load Balancer | 1 external IP | ~$20 |
| Pub/Sub | 10M messages | ~$2 |
| **Total** | | **~$200/month** |

Cost optimization:
- Use preemptible nodes (50% savings)
- Reduce GKE node count for dev/test
- Set BigQuery table expiration
- Sample flow logs (reduce volume)

## Getting Help

- 📖 Full documentation: [docs/DEPLOYMENT.md](./DEPLOYMENT.md)
- 🐛 Report issues: GitHub Issues
- 💬 Discussions: GitHub Discussions
- 📧 Email: support@yourcompany.com

## Cleanup

To delete everything:

```bash
# Via GitHub Actions
# Actions → Setup GCP Infrastructure → Run workflow → Select "destroy"

# Or manually
gcloud container clusters delete pyr-edge-cluster --region=us-central1
gcloud compute addresses delete pyr-edge-ip --global
kubectl delete namespace pyr-edge
```

**Happy flow analyzing!** 🔥

# GitHub Actions Setup Guide

Complete guide for configuring GitHub Actions with Terraform for Pyr-Edge deployment.

## Prerequisites

- GCP account with billing enabled
- GitHub repository (forked or created)
- Anthropic API key

## Step 1: Create GCP Service Account

The service account needs permissions to manage all GCP resources.

```bash
export PROJECT_ID="your-gcp-project-id"

# Create service account
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions" \
  --project=$PROJECT_ID

# Grant required roles
roles=(
  "roles/container.admin"
  "roles/compute.admin"
  "roles/iam.serviceAccountAdmin"
  "roles/iam.serviceAccountUser"
  "roles/resourcemanager.projectIamAdmin"
  "roles/storage.admin"
  "roles/bigquery.admin"
  "roles/pubsub.admin"
  "roles/logging.admin"
  "roles/monitoring.admin"
)

for role in "${roles[@]}"; do
  gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="$role"
done

# Create and download key
gcloud iam service-accounts keys create github-actions-key.json \
  --iam-account=github-actions@$PROJECT_ID.iam.gserviceaccount.com

# Display the key (copy this to GitHub)
cat github-actions-key.json
```

## Step 2: Configure GitHub Secrets

Go to your GitHub repository: **Settings** → **Secrets and variables** → **Actions**

### Required Secrets

Click **New repository secret** and add:

| Secret Name | Value | Description |
|-------------|-------|-------------|
| `GCP_PROJECT_ID` | `your-project-id` | Your GCP project ID |
| `GCP_SA_KEY` | Contents of `github-actions-key.json` | Full JSON key (paste entire content) |
| `ANTHROPIC_API_KEY` | `sk-ant-api03-...` | Your Anthropic Claude API key |

### Optional Variables

Click **Variables** tab, then **New repository variable**:

| Variable Name | Default Value | Description |
|---------------|---------------|-------------|
| `GCP_REGION` | `us-central1` | GCP region for resources |
| `GCP_ZONE` | `us-central1-a` | GCP zone |
| `GKE_CLUSTER_NAME` | `pyr-edge-cluster` | GKE cluster name |
| `GKE_NUM_NODES` | `1` | Initial nodes per zone |
| `GKE_MIN_NODES` | `1` | Min nodes for autoscaling |
| `GKE_MAX_NODES` | `10` | Max nodes for autoscaling |
| `GKE_MACHINE_TYPE` | `n1-standard-2` | GKE node machine type |
| `ENABLE_PREEMPTIBLE_NODES` | `false` | Use preemptible nodes (50% cost savings) |
| `BIGQUERY_DATASET` | `network_flows` | BigQuery dataset name |
| `BIGQUERY_TABLE` | `flows` | BigQuery table name |
| `BIGQUERY_RETENTION_DAYS` | `90` | Data retention in days |
| `ENVIRONMENT` | `prod` | Environment name |

**Note**: If variables are not set, the workflows will use the default values shown above.

## Step 3: Enable GitHub Actions

1. Go to **Settings** → **Actions** → **General**
2. Under **Actions permissions**, select:
   - ✅ Allow all actions and reusable workflows
3. Under **Workflow permissions**, select:
   - ✅ Read and write permissions
   - ✅ Allow GitHub Actions to create and approve pull requests
4. Click **Save**

## Step 4: Deploy Infrastructure with Terraform

### Option A: Automatic (Push to main)

1. Make any change to files in `infrastructure/terraform/`
2. Commit and push to main branch
3. GitHub Actions automatically runs `terraform apply`

```bash
git add infrastructure/terraform/
git commit -m "Deploy infrastructure"
git push origin main
```

### Option B: Manual Workflow Dispatch

1. Go to **Actions** tab
2. Select **Terraform Infrastructure** workflow
3. Click **Run workflow**
4. Select action: **apply**
5. Click **Run workflow**

The workflow will:
- Enable required GCP APIs
- Create GKE cluster
- Set up Pub/Sub topics and subscriptions
- Create BigQuery dataset and tables
- Configure IAM permissions
- Reserve static IP

Wait ~10-15 minutes for completion.

## Step 5: Deploy Application

After infrastructure is ready, deploy the application:

### Option A: Automatic (Push to main)

```bash
# Make any code change
git add .
git commit -m "Deploy application"
git push origin main
```

### Option B: Manual Workflow Dispatch

1. Go to **Actions** tab
2. Select **Build and Deploy** workflow
3. Click **Run workflow**
4. Click **Run workflow**

The workflow will:
- Build Docker images for all services
- Push images to Google Container Registry
- Deploy to GKE cluster
- Wait for rollout completion
- Display external IP address

## Step 6: Verify Deployment

### Check Workflow Status

1. Go to **Actions** tab
2. Click on the running workflow
3. Monitor each job's progress
4. Check logs for any errors

### Check GKE Deployment

```bash
# Get GKE credentials
gcloud container clusters get-credentials pyr-edge-cluster \
  --region=us-central1 \
  --project=$PROJECT_ID

# Check all resources
kubectl get all -n pyr-edge

# Check service status
kubectl get services -n pyr-edge

# Get external IP
kubectl get service frontend -n pyr-edge
```

### Access Dashboard

The external IP is displayed at the end of the deployment workflow.

```bash
# Get the IP
EXTERNAL_IP=$(kubectl get service frontend -n pyr-edge -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

echo "Dashboard: http://$EXTERNAL_IP"
```

Open browser to the IP address.

## Workflow Details

### Terraform Workflow

**File**: `.github/workflows/terraform.yml`

**Triggers**:
- Push to `main` with changes to `infrastructure/terraform/**`
- Pull requests (plan only)
- Manual dispatch

**On Pull Requests**:
- Runs `terraform plan`
- Posts plan as PR comment
- Does not apply changes

**On Push to Main**:
- Runs `terraform plan`
- Automatically runs `terraform apply`
- Creates/updates infrastructure

**Manual Actions**:
- `plan`: Preview changes
- `apply`: Apply changes
- `destroy`: Destroy infrastructure ⚠️

### Deploy Workflow

**File**: `.github/workflows/deploy.yml`

**Triggers**:
- Push to `main` (excluding terraform files and docs)
- Manual dispatch

**Steps**:
1. **Build Phase**:
   - Builds Docker images
   - Tags with git SHA and `latest`
   - Pushes to GCR

2. **Deploy Phase**:
   - Gets GKE credentials
   - Creates namespace and secrets
   - Deploys all services
   - Waits for rollout
   - Displays status

### Test Workflow

**File**: `.github/workflows/test.yml`

**Triggers**:
- Pull requests
- Push to `main`

**Tests**:
- Python linting and tests
- Frontend build and tests

## Customization

### Change GCP Region

Set GitHub variable:
```
GCP_REGION = "europe-west1"
```

### Enable Preemptible Nodes

Set GitHub variable:
```
ENABLE_PREEMPTIBLE_NODES = true
```

This reduces costs by ~50% but nodes can be preempted.

### Change Machine Type

Set GitHub variable:
```
GKE_MACHINE_TYPE = "n1-standard-4"
```

### Adjust Autoscaling

Set GitHub variables:
```
GKE_MIN_NODES = 2
GKE_MAX_NODES = 20
```

## Terraform State Management

### Current Setup

Terraform state is stored locally in the workflow.

**Limitations**:
- State is not shared between workflow runs
- No state locking
- Not suitable for team collaboration

### Recommended: Use GCS Backend

1. Create GCS bucket for state:

```bash
gsutil mb -p $PROJECT_ID -l us-central1 gs://pyr-edge-terraform-state
gsutil versioning set on gs://pyr-edge-terraform-state
```

2. Uncomment backend in `infrastructure/terraform/versions.tf`:

```hcl
backend "gcs" {
  bucket = "pyr-edge-terraform-state"
  prefix = "terraform/state"
}
```

3. Update workflow to initialize with backend:

```yaml
- name: Terraform Init
  run: terraform init -backend-config="bucket=${{ secrets.GCP_PROJECT_ID }}-terraform-state"
```

## Multiple Environments

### Setup

Create separate GitHub environments:

1. Go to **Settings** → **Environments**
2. Create environments: `dev`, `staging`, `prod`
3. Add environment-specific secrets/variables
4. Add required reviewers for `prod`

### Workflow

Update `.github/workflows/terraform.yml`:

```yaml
on:
  push:
    branches:
      - main        # prod
      - staging     # staging
      - develop     # dev

jobs:
  terraform:
    environment: ${{ github.ref == 'refs/heads/main' && 'prod' ||
                     github.ref == 'refs/heads/staging' && 'staging' || 'dev' }}
```

## Troubleshooting

### Workflow Fails with "Permission Denied"

**Cause**: Service account lacks required permissions

**Solution**:
```bash
# Re-grant all permissions
./scripts/grant-github-actions-permissions.sh
```

### Terraform State Lock

**Cause**: Previous workflow didn't complete

**Solution**: Run workflow with `destroy` then `apply`

### Docker Build Fails

**Cause**: Build issues or dependency problems

**Solution**:
1. Check workflow logs
2. Test build locally:
   ```bash
   cd services/api
   docker build -t test .
   ```

### GKE Deployment Timeout

**Cause**: Images not pulling or health checks failing

**Solution**:
```bash
# Check pod status
kubectl describe pod -n pyr-edge <pod-name>

# Check logs
kubectl logs -n pyr-edge <pod-name>
```

### External IP Not Assigned

**Cause**: LoadBalancer still provisioning

**Solution**: Wait 5-10 minutes, then:
```bash
kubectl get service frontend -n pyr-edge
```

## Security Best Practices

### Service Account Key

- ⚠️ Never commit service account keys to git
- ✅ Store only in GitHub Secrets
- ✅ Rotate keys every 90 days
- ✅ Use minimal required permissions

### Branch Protection

Enable for `main` branch:

1. Go to **Settings** → **Branches**
2. Add rule for `main`
3. Enable:
   - ✅ Require pull request reviews
   - ✅ Require status checks (Tests must pass)
   - ✅ Require branches to be up to date
   - ✅ Include administrators

### Secrets Management

- Use GitHub Secrets for sensitive data
- Use GitHub Variables for non-sensitive config
- Never log secret values
- Use separate secrets per environment

## Cost Management

### Monitor Workflow Usage

GitHub Actions is free for public repos, but has limits for private repos:

- Free: 2,000 minutes/month
- Each workflow run: ~10-15 minutes

**Tips**:
- Use `paths` filters to avoid unnecessary runs
- Use `if` conditions to skip jobs when possible
- Cache Docker layers

### GCP Costs

Monitor with:
```bash
# Enable billing export
gcloud services enable cloudbilling.googleapis.com

# Check current usage
gcloud billing accounts list
```

Set up budget alerts in GCP Console.

## Next Steps

1. ✅ Configure GitHub secrets
2. ✅ Run Terraform workflow to create infrastructure
3. ✅ Run Deploy workflow to deploy application
4. ✅ Configure flow log sources
5. ✅ Set up monitoring and alerts
6. ✅ Enable branch protection

For detailed deployment instructions, see [DEPLOYMENT.md](./DEPLOYMENT.md).

# GitHub Actions Workflows

This directory contains GitHub Actions workflows for CI/CD.

## Workflows

### 1. Build and Deploy (`build-and-deploy.yml`)

Automatically builds Docker images and deploys to GKE when code is pushed to the main branch.

**Triggers:**
- Push to `main` branch
- Manual workflow dispatch

**Required Secrets:**
- `GCP_PROJECT_ID`: Your GCP project ID
- `GCP_SA_KEY`: Service account JSON key with permissions for GCR and GKE
- `ANTHROPIC_API_KEY`: Your Anthropic Claude API key

**Steps:**
1. Builds Docker images for ingestion, API, and frontend
2. Pushes images to Google Container Registry
3. Deploys to GKE cluster
4. Waits for rollout to complete

### 2. Run Tests (`test.yml`)

Runs tests for all services on pull requests and pushes.

**Triggers:**
- Pull request to `main`
- Push to `main`

**Tests:**
- Python tests for ingestion and API services
- Frontend build and tests
- Code linting

### 3. Setup Infrastructure (`setup-infra.yml`)

Manual workflow to create or destroy GCP infrastructure.

**Trigger:**
- Manual workflow dispatch only

**Actions:**
- `create`: Sets up GKE cluster, service accounts, Pub/Sub, BigQuery
- `update`: Updates IAM permissions
- `destroy`: Tears down infrastructure (use with caution!)

## Setup Instructions

### 1. Create GCP Service Account

```bash
# Set your project ID
PROJECT_ID="your-project-id"

# Create service account for GitHub Actions
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions" \
  --project=$PROJECT_ID

# Grant necessary permissions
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
```

### 2. Configure GitHub Secrets and Variables

Go to your GitHub repository: **Settings** → **Secrets and variables** → **Actions**

#### Required Secrets

| Secret Name | Value |
|-------------|-------|
| `GCP_PROJECT_ID` | Your GCP project ID |
| `GCP_SA_KEY` | Contents of `github-actions-key.json` |
| `ANTHROPIC_API_KEY` | Your Anthropic Claude API key |

#### Optional Variables

Configure these to override defaults:

| Variable Name | Default | Description |
|---------------|---------|-------------|
| `GCP_REGION` | `us-central1` | GCP region |
| `GKE_CLUSTER_NAME` | `pyr-edge-cluster` | Cluster name |
| `GKE_NUM_NODES` | `1` | Initial nodes |
| `GKE_MIN_NODES` | `1` | Min autoscale nodes |
| `GKE_MAX_NODES` | `10` | Max autoscale nodes |
| `GKE_MACHINE_TYPE` | `n1-standard-2` | Machine type |
| `ENABLE_PREEMPTIBLE_NODES` | `false` | Use preemptible nodes |
| `BIGQUERY_RETENTION_DAYS` | `90` | Data retention |

### 3. Deploy Infrastructure with Terraform

#### Option A: Automatic (recommended)
Push changes to `infrastructure/terraform/` to main branch

#### Option B: Manual
1. Go to **Actions** tab
2. Select **Terraform Infrastructure**
3. Click **Run workflow** → select **apply**

### 4. Deploy Application

Push code changes to main branch, or manually trigger **Build and Deploy** workflow.

See [docs/GITHUB_SETUP.md](../../docs/GITHUB_SETUP.md) for detailed setup instructions.

## Workflow Customization

### Changing Regions

Edit the `GCP_REGION` environment variable in workflow files:

```yaml
env:
  GCP_REGION: us-central1  # Change to your preferred region
```

### Changing Cluster Size

Edit the GKE cluster creation command in `setup-infra.yml`:

```yaml
--num-nodes=3           # Initial nodes per zone
--min-nodes=3          # Minimum nodes for autoscaling
--max-nodes=10         # Maximum nodes for autoscaling
--machine-type=n1-standard-2  # Machine type
```

### Adding Staging Environment

Create separate workflows with different environment configurations:

```yaml
# staging-deploy.yml
on:
  push:
    branches:
      - develop

env:
  GCP_PROJECT_ID: ${{ secrets.GCP_PROJECT_ID_STAGING }}
  GKE_CLUSTER: pyr-edge-cluster-staging
```

## Troubleshooting

### Build Fails

Check:
- GCP service account has necessary permissions
- Docker images build successfully locally
- All required secrets are set

### Deploy Fails

Check:
- GKE cluster exists and is running
- Service account has GKE admin permissions
- Kubernetes manifests are valid

### Tests Fail

Check:
- Dependencies are correctly specified in requirements.txt/package.json
- Tests pass locally
- Test files are in correct directories

## Security Notes

- Never commit service account keys to repository
- Use GitHub Secrets for all sensitive data
- Rotate service account keys regularly
- Use least-privilege IAM roles
- Enable branch protection on main branch
- Require PR reviews before merging

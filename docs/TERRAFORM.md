# Terraform Infrastructure Guide

This guide explains how to manage Pyr-Edge infrastructure using Terraform.

## Overview

Terraform manages all GCP infrastructure:
- GKE cluster with autoscaling
- Pub/Sub topics and subscriptions
- BigQuery dataset, tables, and views
- Service accounts and IAM permissions
- Static IP for ingress
- Required GCP APIs

## Prerequisites

- GCP account with billing
- `terraform` CLI (v1.5+)
- `gcloud` CLI configured
- Appropriate GCP permissions

## Directory Structure

```
infrastructure/terraform/
├── versions.tf           # Terraform and provider versions
├── variables.tf          # Input variables
├── terraform.tfvars      # Variable values (gitignored)
├── main.tf              # Main resources and APIs
├── gke.tf               # GKE cluster configuration
├── pubsub.tf            # Pub/Sub topics and subscriptions
├── bigquery.tf          # BigQuery dataset and tables
└── outputs.tf           # Output values
```

## Local Setup

### 1. Install Terraform

```bash
# macOS
brew install terraform

# Linux
wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
unzip terraform_1.6.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/
```

### 2. Configure Variables

Copy the example file:

```bash
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
project_id = "your-gcp-project-id"
region     = "us-central1"

# GKE Configuration
gke_num_nodes          = 1
gke_machine_type       = "n1-standard-2"
gke_min_nodes          = 1
gke_max_nodes          = 10
enable_preemptible_nodes = false

# BigQuery Configuration
bigquery_retention_days = 90

environment = "prod"
```

### 3. Initialize Terraform

```bash
terraform init
```

This downloads required providers and modules.

## Terraform Commands

### Plan

Preview changes without applying:

```bash
terraform plan
```

Save plan to file:

```bash
terraform plan -out=tfplan
```

### Apply

Create or update infrastructure:

```bash
# Interactive approval
terraform apply

# Auto-approve (use in CI/CD)
terraform apply -auto-approve

# Apply saved plan
terraform apply tfplan
```

### Destroy

**Warning**: This deletes all resources!

```bash
# Preview deletion
terraform plan -destroy

# Destroy with confirmation
terraform destroy

# Auto-approve destruction
terraform destroy -auto-approve
```

### Show

View current state:

```bash
terraform show
```

### Output

Display output values:

```bash
# All outputs
terraform output

# Specific output
terraform output static_ip_address

# JSON format
terraform output -json
```

### State

Manage Terraform state:

```bash
# List resources
terraform state list

# Show resource details
terraform state show google_container_cluster.pyr_edge

# Remove resource from state
terraform state rm google_container_cluster.pyr_edge
```

## Variables Reference

### Required

| Variable | Type | Description |
|----------|------|-------------|
| `project_id` | string | GCP Project ID |

### Optional

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `region` | string | `us-central1` | GCP region |
| `zone` | string | `us-central1-a` | GCP zone |
| `cluster_name` | string | `pyr-edge-cluster` | GKE cluster name |
| `gke_num_nodes` | number | `1` | Nodes per zone |
| `gke_machine_type` | string | `n1-standard-2` | Node machine type |
| `gke_min_nodes` | number | `1` | Min autoscale nodes |
| `gke_max_nodes` | number | `10` | Max autoscale nodes |
| `enable_preemptible_nodes` | bool | `false` | Use preemptible nodes |
| `bigquery_dataset` | string | `network_flows` | Dataset name |
| `bigquery_table` | string | `flows` | Table name |
| `bigquery_retention_days` | number | `90` | Data retention days |
| `environment` | string | `prod` | Environment name |
| `labels` | map(string) | `{...}` | Resource labels |

## Outputs Reference

| Output | Description |
|--------|-------------|
| `cluster_name` | GKE cluster name |
| `cluster_endpoint` | GKE API endpoint (sensitive) |
| `service_account_email` | Service account email |
| `static_ip_address` | Static IP for ingress |
| `pubsub_topics` | Pub/Sub topic names |
| `bigquery_dataset` | BigQuery dataset ID |
| `kubectl_connection_command` | Command to connect to cluster |

## State Management

### Local State (Default)

Terraform stores state in `terraform.tfstate` file locally.

**Limitations**:
- Not suitable for teams
- No locking
- Risk of state loss

### Remote State (Recommended)

Store state in Google Cloud Storage for team collaboration.

#### Setup GCS Backend

1. Create GCS bucket:

```bash
PROJECT_ID="your-project-id"
BUCKET_NAME="${PROJECT_ID}-terraform-state"

gsutil mb -p $PROJECT_ID -l us-central1 gs://$BUCKET_NAME
gsutil versioning set on gs://$BUCKET_NAME
```

2. Enable state locking (optional):

```bash
# Create Cloud Storage notification
gsutil notification create -t terraform-state-lock -f json gs://$BUCKET_NAME
```

3. Update `versions.tf`:

```hcl
terraform {
  backend "gcs" {
    bucket = "your-project-terraform-state"
    prefix = "terraform/state"
  }
}
```

4. Migrate state:

```bash
terraform init -migrate-state
```

### State Locking

GCS backend provides automatic state locking to prevent concurrent modifications.

## Resource Management

### Targeting Specific Resources

Apply changes to specific resources:

```bash
# Apply only GKE changes
terraform apply -target=google_container_cluster.pyr_edge

# Destroy only Pub/Sub
terraform destroy -target=google_pubsub_topic.flow_logs_aws
```

### Import Existing Resources

Import manually created resources:

```bash
# Import GKE cluster
terraform import google_container_cluster.pyr_edge \
  projects/PROJECT_ID/locations/REGION/clusters/CLUSTER_NAME

# Import BigQuery dataset
terraform import google_bigquery_dataset.network_flows \
  projects/PROJECT_ID/datasets/DATASET_ID
```

### Tainting Resources

Force resource recreation:

```bash
# Mark for recreation
terraform taint google_container_node_pool.pyr_edge_primary

# Apply to recreate
terraform apply
```

## Modules

### Custom Modules

Create reusable modules:

```
modules/
├── gke/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
└── pubsub/
    ├── main.tf
    ├── variables.tf
    └── outputs.tf
```

Use in main configuration:

```hcl
module "gke" {
  source = "./modules/gke"

  project_id   = var.project_id
  cluster_name = var.cluster_name
  region       = var.region
}
```

## Best Practices

### 1. Version Control

- ✅ Commit `.tf` files
- ❌ Never commit `terraform.tfvars`
- ❌ Never commit `.tfstate` files
- ✅ Use `.gitignore`

### 2. Variable Management

- Use `terraform.tfvars` for sensitive values
- Use `terraform.tfvars.example` as template
- Document all variables
- Provide sensible defaults

### 3. State Management

- Use remote state for teams
- Enable state locking
- Version state bucket
- Backup state regularly

### 4. Resource Organization

- Group related resources in separate files
- Use consistent naming conventions
- Add descriptive comments
- Use locals for computed values

### 5. Security

- Use service accounts with minimal permissions
- Enable audit logging
- Use private GKE clusters
- Encrypt sensitive outputs

## Workspaces

Manage multiple environments:

```bash
# Create workspace
terraform workspace new dev
terraform workspace new staging
terraform workspace new prod

# List workspaces
terraform workspace list

# Switch workspace
terraform workspace select prod

# Show current workspace
terraform workspace show
```

Use in configuration:

```hcl
locals {
  environment = terraform.workspace
  node_count  = terraform.workspace == "prod" ? 3 : 1
}
```

## Troubleshooting

### State Lock Error

```
Error: Error acquiring the state lock
```

**Solution**:
```bash
# Force unlock (use with caution)
terraform force-unlock LOCK_ID
```

### Provider Version Conflict

```
Error: Failed to query available provider packages
```

**Solution**:
```bash
# Update provider versions
terraform init -upgrade
```

### Resource Already Exists

```
Error: A resource with the same name already exists
```

**Solution**:
```bash
# Import existing resource
terraform import RESOURCE_TYPE.NAME RESOURCE_ID
```

### Permission Denied

```
Error: googleapi: Error 403: Permission denied
```

**Solution**:
- Check service account has required roles
- Verify project ID is correct
- Enable required APIs

## Migration from Shell Scripts

If you previously used shell scripts:

1. Run Terraform to import existing resources
2. Verify state matches actual infrastructure
3. Remove manual resources not in Terraform
4. Update GitHub Actions workflows
5. Test in dev environment first

## Cost Estimation

Use Infracost for cost estimates:

```bash
# Install Infracost
brew install infracost

# Register for API key
infracost register

# Generate cost estimate
infracost breakdown --path .

# Compare changes
infracost diff --path .
```

## Further Reading

- [Terraform Documentation](https://www.terraform.io/docs)
- [Google Provider Docs](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
- [Terraform Best Practices](https://www.terraform-best-practices.com/)
- [GCP Terraform Samples](https://github.com/terraform-google-modules)

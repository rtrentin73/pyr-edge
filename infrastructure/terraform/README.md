# Pyr-Edge Terraform Configuration

Infrastructure as Code for Pyr-Edge using Terraform.

## Quick Start

```bash
# 1. Copy example vars
cp terraform.tfvars.example terraform.tfvars

# 2. Edit with your values
vi terraform.tfvars

# 3. Initialize Terraform
terraform init

# 4. Preview changes
terraform plan

# 5. Apply infrastructure
terraform apply
```

## What Gets Created

- **GKE Cluster**: Regional cluster with autoscaling node pool
- **Pub/Sub**: Topics and subscriptions for AWS, Azure, GCP flow logs
- **BigQuery**: Dataset, flows table, and analytical views
- **IAM**: Service account with required permissions
- **Networking**: Static IP for ingress
- **APIs**: All required GCP APIs enabled

## Configuration

### Required Variables

```hcl
project_id = "your-gcp-project-id"
```

### Optional Variables

See [variables.tf](./variables.tf) for all configurable options.

Common customizations:

```hcl
# Region
region = "europe-west1"

# GKE sizing
gke_num_nodes   = 3
gke_machine_type = "n1-standard-4"

# Cost optimization
enable_preemptible_nodes = true

# Data retention
bigquery_retention_days = 30
```

## Outputs

After applying, view outputs:

```bash
# All outputs
terraform output

# Specific output
terraform output static_ip_address

# Connect to cluster
eval $(terraform output -raw kubectl_connection_command)
```

## State Management

### Local State (Default)

State stored in `terraform.tfstate` file.

⚠️ Not recommended for teams or production.

### Remote State (Recommended)

Store state in GCS:

1. Create bucket:
   ```bash
   gsutil mb -p PROJECT_ID -l us-central1 gs://PROJECT_ID-terraform-state
   gsutil versioning set on gs://PROJECT_ID-terraform-state
   ```

2. Uncomment backend in `versions.tf`

3. Initialize:
   ```bash
   terraform init -migrate-state
   ```

## GitHub Actions Integration

This Terraform configuration is designed to work with GitHub Actions.

Workflows automatically:
- Create `terraform.tfvars` from GitHub secrets/variables
- Run `terraform plan` on PRs
- Run `terraform apply` on merge to main

See [../../.github/workflows/terraform.yml](../../.github/workflows/terraform.yml)

## Directory Structure

```
.
├── versions.tf        # Terraform and provider versions
├── variables.tf       # Input variable definitions
├── terraform.tfvars   # Variable values (gitignored)
├── main.tf           # Main resources, APIs, networking
├── gke.tf            # GKE cluster and node pools
├── pubsub.tf         # Pub/Sub topics and subscriptions
├── bigquery.tf       # BigQuery dataset, tables, views
└── outputs.tf        # Output values
```

## Cost Estimation

Approximate monthly costs (us-central1):

| Resource | Configuration | Cost |
|----------|--------------|------|
| GKE | 3 x n1-standard-2 nodes | ~$150 |
| BigQuery | 100GB storage, 1TB queries | ~$30 |
| Load Balancer | 1 external IP | ~$20 |
| Pub/Sub | 10M messages | ~$2 |
| **Total** | | **~$200/month** |

Reduce costs:
- Set `enable_preemptible_nodes = true` (50% savings)
- Reduce `gke_num_nodes`
- Decrease `bigquery_retention_days`

## Common Commands

```bash
# Initialize
terraform init

# Format code
terraform fmt -recursive

# Validate
terraform validate

# Plan changes
terraform plan

# Apply changes
terraform apply

# Destroy infrastructure
terraform destroy

# Show current state
terraform show

# List resources
terraform state list

# Import existing resource
terraform import RESOURCE_TYPE.NAME RESOURCE_ID
```

## Troubleshooting

### State Lock

```bash
terraform force-unlock LOCK_ID
```

### Provider Upgrade

```bash
terraform init -upgrade
```

### Resource Conflict

```bash
terraform import google_container_cluster.pyr_edge \
  projects/PROJECT/locations/REGION/clusters/CLUSTER
```

## Documentation

- [Terraform Guide](../../docs/TERRAFORM.md) - Complete Terraform documentation
- [GitHub Setup](../../docs/GITHUB_SETUP.md) - GitHub Actions integration
- [Variables Reference](./variables.tf) - All configuration options
- [Outputs Reference](./outputs.tf) - Available outputs

## Support

For issues:
1. Check [docs/TERRAFORM.md](../../docs/TERRAFORM.md) for troubleshooting
2. Review workflow logs in GitHub Actions
3. Open GitHub issue with details

# Pyr-Edge

![Pyr-Edge Logo](frontend/pyr-edge.png)

Cloud-native network flow analysis platform with AI-powered insights.

## Overview

Pyr-Edge ingests VPC flow logs from AWS, Azure, and GCP, providing real-time analysis, anomaly detection, and natural language querying capabilities through an intuitive web interface.

## Features

- **Multi-Cloud Flow Ingestion**: Support for AWS VPC Flow Logs, Azure VNet Flow Logs, and GCP VPC Flow Logs
- **AI-Powered Analysis**:
  - Anomaly detection using Vertex AI
  - Automated traffic classification
  - Natural language querying with Claude API
- **Real-time Dashboard**: Built with Svelte for responsive, interactive visualization
- **Scalable Architecture**: Kubernetes-based deployment on GKE
- **BigQuery Integration**: Fast, SQL-based flow analytics
- **GitHub Actions CI/CD**: Automated build and deployment pipeline

## Quick Start

Get up and running in 30 minutes using Terraform and GitHub Actions!

```bash
# 1. Fork and clone repository
git clone https://github.com/YOUR_USERNAME/pyr-edge.git

# 2. Configure GitHub secrets (GCP_PROJECT_ID, GCP_SA_KEY, ANTHROPIC_API_KEY)
#    See docs/GITHUB_SETUP.md for detailed instructions

# 3. Deploy infrastructure with Terraform via GitHub Actions
#    Actions → Terraform Infrastructure → Run workflow → apply

# 4. Deploy application via GitHub Actions
#    Actions → Build and Deploy → Run workflow

# 5. Access dashboard at LoadBalancer IP
kubectl get service frontend -n pyr-edge
```

See [docs/GITHUB_SETUP.md](./docs/GITHUB_SETUP.md) for complete setup guide.

## Documentation

- 📚 [Architecture Overview](./ARCHITECTURE.md)
- 🚀 [Quick Start Guide](./docs/QUICKSTART.md)
- 🔧 [GitHub Actions Setup](./docs/GITHUB_SETUP.md)
- 🏗️ [Terraform Guide](./docs/TERRAFORM.md)
- 📖 [Deployment Guide](./docs/DEPLOYMENT.md)
- 🔌 [Flow Log Setup](./docs/flow-log-setup.md)
- ⚙️ [GitHub Actions Workflows](./.github/workflows/README.md)

## Architecture

See [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed architecture documentation.

```
┌─────────────────────────────────────────────────────────────────┐
│              AWS / Azure / GCP VPC Flow Logs                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Cloud Pub/Sub Topics                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Ingestion Service (GKE)                             │
│  • Parse & normalize flows                                       │
│  • GeoIP enrichment                                              │
│  • Write to BigQuery                                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BigQuery                                    │
│  • Partitioned & clustered tables                                │
│  • Real-time analytics                                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              FastAPI Backend (GKE)                               │
│  • REST & WebSocket APIs                                         │
│  • Claude-powered AI queries                                     │
│  • Anomaly detection                                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Svelte Frontend (GKE)                            │
│  • Real-time dashboard                                           │
│  • Flow visualization                                            │
│  • AI chat interface                                             │
└─────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
pyr-edge/
├── .github/
│   └── workflows/          # GitHub Actions CI/CD pipelines
├── services/
│   ├── ingestion/          # Flow log ingestion service
│   ├── api/                # FastAPI backend
│   ├── ml-pipeline/        # Anomaly detection pipeline
│   └── classification/     # Traffic classification service
├── frontend/
│   └── pyr-edge-ui/        # Svelte frontend application
├── infrastructure/
│   ├── bigquery/           # BigQuery schema and setup
│   ├── k8s/                # Kubernetes manifests
│   └── terraform/          # Terraform IaC (optional)
├── scripts/                # Deployment and utility scripts
└── docs/                   # Documentation
```

## Prerequisites

- Google Cloud Platform account with billing enabled
- GitHub account
- Anthropic API key ([get one here](https://console.anthropic.com/))

Optional for local development:
- `gcloud` CLI
- `kubectl`
- Docker
- Node.js 20+
- Python 3.11+

## Deployment

### GitHub Actions with Terraform (Recommended)

Pyr-Edge uses Terraform for infrastructure management and GitHub Actions for CI/CD.

**Quick Setup:**

1. **Fork and clone** the repository
2. **Configure GitHub secrets**: `GCP_PROJECT_ID`, `GCP_SA_KEY`, `ANTHROPIC_API_KEY`
3. **Deploy infrastructure**: Run "Terraform Infrastructure" workflow → apply
4. **Deploy application**: Run "Build and Deploy" workflow

See [docs/GITHUB_SETUP.md](./docs/GITHUB_SETUP.md) for detailed instructions.

### Manual Deployment with Terraform

```bash
# Set up infrastructure with Terraform
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
terraform init
terraform plan
terraform apply

# Build and push images
./scripts/build-all.sh

# Deploy to GKE
./scripts/deploy.sh
```

See [docs/TERRAFORM.md](./docs/TERRAFORM.md) for Terraform details.

## Configuration

### Flow Log Sources

Configure your cloud providers to send flow logs to Pyr-Edge:

- **AWS VPC Flow Logs** → S3 → Lambda → Pub/Sub
- **Azure VNet Flow Logs** → Event Hub → Azure Function → Pub/Sub
- **GCP VPC Flow Logs** → Direct to Pub/Sub

See [docs/flow-log-setup.md](./docs/flow-log-setup.md) for detailed setup.

### Required Secrets

Set in GitHub repository secrets:

| Secret | Description |
|--------|-------------|
| `GCP_PROJECT_ID` | Your GCP project ID |
| `GCP_SA_KEY` | Service account JSON key |
| `ANTHROPIC_API_KEY` | Claude API key |

## Usage

### Dashboard

Access the web UI to view:
- Real-time flow statistics
- Top talkers by bandwidth
- Protocol distribution
- Geographic flow visualization

### AI Queries

Ask questions in natural language:
- "Show me all traffic from China in the last hour"
- "What are the top 10 IPs by bandwidth?"
- "Find unusual traffic patterns"

### API

Query flows programmatically:

```bash
# Get recent flows
curl http://FRONTEND_IP/api/v1/flows?limit=10

# Get statistics
curl http://FRONTEND_IP/api/v1/stats/summary

# AI query
curl -X POST http://FRONTEND_IP/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me top talkers"}'
```

## Development

### Local Development

```bash
# API service
cd services/api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend/pyr-edge-ui
npm install
npm run dev
```

### Running Tests

```bash
# Python tests
pytest services/*/tests/

# Frontend tests
cd frontend/pyr-edge-ui
npm test
```

### Code Quality

```bash
# Lint Python code
flake8 services/
black services/

# Lint JavaScript
cd frontend/pyr-edge-ui
npm run lint
```

## Monitoring

Access monitoring dashboards:

- **Cloud Console**: https://console.cloud.google.com
- **GKE Workloads**: Kubernetes Engine → Workloads
- **Cloud Logging**: Operations → Logging
- **BigQuery**: BigQuery Studio

```bash
# View logs
kubectl logs -n pyr-edge -l app=api-service --tail=100

# Check service status
kubectl get all -n pyr-edge

# Monitor resource usage
kubectl top pods -n pyr-edge
```

## Troubleshooting

Common issues and solutions:

**No flows appearing:**
- Check Pub/Sub topics have messages
- Verify ingestion service logs
- Check service account permissions

**Deployment fails:**
- Ensure all GitHub secrets are set
- Verify GCP project has billing enabled
- Check workflow logs in Actions tab

**Dashboard not loading:**
- Check frontend service has external IP
- Verify LoadBalancer is provisioned
- Check firewall rules

See [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md#troubleshooting) for more details.

## Cost Optimization

Estimated costs (us-central1):

| Resource | Monthly Cost |
|----------|--------------|
| GKE (3 nodes) | ~$150 |
| BigQuery | ~$30 |
| Load Balancer | ~$20 |
| Pub/Sub | ~$2 |
| **Total** | **~$200** |

Tips to reduce costs:
- Use preemptible nodes (50% savings)
- Set BigQuery table expiration
- Sample flow logs to reduce volume
- Scale down for dev/test environments

## Contributing

We welcome contributions!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](./LICENSE) file for details.

## Support

- 📖 Documentation: [docs/](./docs/)
- 🐛 Issues: [GitHub Issues](https://github.com/YOUR_REPO/pyr-edge/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/YOUR_REPO/pyr-edge/discussions)
- 📧 Email: support@yourcompany.com

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/), [Svelte](https://svelte.dev/), and [Google Cloud](https://cloud.google.com/)
- AI powered by [Anthropic Claude](https://www.anthropic.com/)
- Network analysis inspired by modern observability platforms

---

**Ready to analyze your network flows?** Get started with the [Quick Start Guide](./docs/QUICKSTART.md)!

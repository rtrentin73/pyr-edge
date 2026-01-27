# Pyr-Edge Architecture

## Overview
Pyr-Edge is a cloud-native network flow analysis platform that ingests VPC flow logs from AWS, Azure, and GCP, and provides AI-powered analysis capabilities including anomaly detection, traffic classification, and natural language querying.

## Architecture Components

```
┌─────────────────────────────────────────────────────────────────┐
│                        Data Sources                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  AWS VPC     │  │  Azure VNet  │  │  GCP VPC     │         │
│  │  Flow Logs   │  │  Flow Logs   │  │  Flow Logs   │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
└─────────┼──────────────────┼──────────────────┼────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Ingestion Layer (GKE)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │         Flow Ingestion Service (Python/Go)                │  │
│  │  - Receives flows from Cloud Pub/Sub topics              │  │
│  │  - Normalizes different flow formats                      │  │
│  │  - Enriches with metadata (GeoIP, DNS)                   │  │
│  └────────────────────────┬─────────────────────────────────┘  │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Processing Layer                            │
│  ┌────────────────┐           ┌────────────────┐               │
│  │  Cloud Pub/Sub │──────────▶│  Cloud         │               │
│  │  (Streaming)   │           │  Dataflow      │               │
│  └────────────────┘           └────────┬───────┘               │
└─────────────────────────────────────────┼───────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Storage Layer                              │
│  ┌──────────────────┐              ┌──────────────────┐        │
│  │   BigQuery       │              │  Cloud Storage   │        │
│  │  (Flow Data)     │              │  (Raw Logs)      │        │
│  │  - Partitioned   │              │  - Archival      │        │
│  │  - Clustered     │              │  - Lifecycle     │        │
│  └─────────┬────────┘              └──────────────────┘        │
└────────────┼───────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI/ML Layer                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Anomaly Detection (Vertex AI)                          │   │
│  │  - Isolation Forest / Autoencoders                      │   │
│  │  - Real-time scoring                                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Traffic Classification Service                         │   │
│  │  - Protocol identification                              │   │
│  │  - Application mapping                                  │   │
│  └─────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Natural Language Query (Claude API)                    │   │
│  │  - Query understanding                                  │   │
│  │  - BigQuery SQL generation                              │   │
│  │  - Result interpretation                                │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────┬────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    API Layer (GKE)                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  FastAPI Backend                                        │   │
│  │  - REST endpoints for flows, alerts, stats             │   │
│  │  - WebSocket for real-time updates                     │   │
│  │  - Authentication (Cloud IAM/OAuth2)                   │   │
│  └────────────────────────┬────────────────────────────────┘   │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Frontend (Cloud Run/GKE)                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Svelte SPA                                             │   │
│  │  - Real-time dashboard                                  │   │
│  │  - Flow visualization                                   │   │
│  │  - AI chat interface                                    │   │
│  │  - Alert management                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Infrastructure
- **GKE (Google Kubernetes Engine)**: Container orchestration
- **Cloud Pub/Sub**: Message queue for flow ingestion
- **Cloud Load Balancing**: Traffic distribution
- **Cloud Armor**: DDoS protection and security

### Storage
- **BigQuery**: Primary data warehouse for flow analytics
- **Cloud Storage**: Raw log archival
- **Cloud Memorystore (Redis)**: Caching layer

### Backend Services
- **Python 3.11+**: Primary language
- **FastAPI**: REST API framework
- **gRPC**: Internal service communication
- **Apache Beam**: Data processing pipelines

### AI/ML
- **Vertex AI**: Anomaly detection models
- **Anthropic Claude API**: Natural language query processing
- **scikit-learn**: Traffic classification
- **TensorFlow**: Deep learning models

### Frontend
- **Svelte 4**: Frontend framework
- **SvelteKit**: Application framework
- **D3.js/Chart.js**: Data visualization
- **Tailwind CSS**: Styling

### DevOps
- **Cloud Build**: CI/CD
- **Terraform**: Infrastructure as Code
- **Cloud Monitoring**: Observability
- **Cloud Logging**: Log aggregation

## Data Flow

1. **Ingestion**: VPC flow logs from AWS/Azure/GCP are published to Cloud Pub/Sub topics
2. **Parsing**: Flow ingestion service subscribes to topics, normalizes formats
3. **Enrichment**: Add GeoIP, DNS, and metadata
4. **Storage**: Write to BigQuery (structured) and Cloud Storage (raw)
5. **Analysis**:
   - Real-time anomaly detection via Vertex AI
   - Traffic classification service
   - On-demand natural language queries via Claude API
6. **Presentation**: API serves data to Svelte frontend via REST/WebSocket

## Flow Log Formats

### AWS VPC Flow Logs
```
version account-id interface-id srcaddr dstaddr srcport dstport protocol packets bytes start end action log-status
```

### Azure VNet Flow Logs
```json
{
  "time": "2024-01-01T00:00:00.000Z",
  "systemId": "...",
  "category": "NetworkSecurityGroupFlowEvent",
  "properties": {
    "flows": [...]
  }
}
```

### GCP VPC Flow Logs
```json
{
  "jsonPayload": {
    "src_ip": "10.0.0.1",
    "dest_ip": "10.0.0.2",
    "src_port": 443,
    "dest_port": 52314,
    "protocol": 6,
    "packets": 10,
    "bytes": 5000
  }
}
```

## Security Considerations

- **Authentication**: OAuth2 + Cloud IAM
- **Authorization**: RBAC with Cloud IAM
- **Encryption**: TLS everywhere, data encrypted at rest
- **Network Security**: VPC Service Controls, Private GKE cluster
- **Secrets Management**: Secret Manager for API keys

## Scalability

- **Horizontal scaling**: GKE auto-scaling for services
- **BigQuery**: Automatically scales for query workloads
- **Pub/Sub**: Handles millions of messages per second
- **Caching**: Redis for frequently accessed data

## Monitoring & Observability

- **Metrics**: Cloud Monitoring (Prometheus-compatible)
- **Logging**: Structured logging to Cloud Logging
- **Tracing**: Cloud Trace for distributed tracing
- **Alerting**: Cloud Monitoring alerts to Pub/Sub/Email/Slack

## Cost Optimization

- **BigQuery**: Partitioning and clustering for query efficiency
- **Committed Use Discounts**: For GKE and Compute
- **Data Lifecycle**: Archive old data to cheaper storage
- **Preemptible Nodes**: For batch processing workloads

## Roadmap

See [ROADMAP.md](./ROADMAP.md) for planned improvements and future enhancements.

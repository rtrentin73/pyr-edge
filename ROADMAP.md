# Pyr-Edge Roadmap

This document outlines the planned improvements and future enhancements for Pyr-Edge.

## 🔴 High Priority

| Feature | Description | Status |
|---------|-------------|--------|
| **ML Pipeline Implementation** | Build out `services/ml-pipeline/` with PyTorch for custom anomaly detection and traffic classification models, replacing reliance on pre-scored data | Planned |
| **LLM Observability (Langfuse)** | Add Langfuse instrumentation to track Claude prompts/responses, latency, token usage, and costs in the AI Query service | Planned |
| **Multi-LLM Provider Support** | Integrate LiteLLM to support multiple LLM providers (OpenAI, Claude, Gemini) with automatic fallback and unified API | Planned |

## 🟡 Medium Priority

| Feature | Description | Status |
|---------|-------------|--------|
| **Feature Store (Redis)** | Implement Redis caching for frequently-accessed flow statistics and dashboard data to reduce BigQuery load | Planned |
| **Prometheus Metrics Endpoint** | Add `/metrics` endpoint to API service for latency, throughput, and request monitoring with Grafana dashboards | Planned |
| **ML Experiment Tracking (ClearML)** | Integrate ClearML for experiment tracking, model versioning, and training pipeline orchestration in the ML pipeline | Planned |

## 🟢 Future Enhancements

| Feature | Description | Status |
|---------|-------------|--------|
| **eBPF Network Probes** | Add Cilium/Tetragon integration for deeper container-level network visibility beyond VPC flow logs | Future |
| **GPU Model Serving** | Deploy TorchServe or NVIDIA Triton with GPU node pools for high-performance local model inference | Future |
| **RAG for AI Copilot** | Integrate LangChain + Milvus for Retrieval-Augmented Generation, enabling AI to reference historical incidents and runbooks | Future |
| **Kafka/EventHub Integration** | Add support for Kafka and Azure EventHub as alternative streaming ingestion sources | Future |

## Architecture Evolution

```
Current State                          Future State
─────────────────                      ─────────────────
VPC Flow Logs                          VPC Flow Logs + eBPF Probes
     │                                        │
     ▼                                        ▼
Cloud Pub/Sub                          Kafka / Pub/Sub / EventHub
     │                                        │
     ▼                                        ▼
Ingestion Service                      Feature Engineering Pipeline
     │                                   │         │
     ▼                                   ▼         ▼
BigQuery                              Parquet    Redis (Online)
     │                                (Offline)   Features
     ▼                                   │
Vertex AI (Anomaly)                      ▼
     │                                PyTorch Models
     ▼                                   │
Claude API (NL Query)                    ▼
     │                                TorchServe / Triton (GPU)
     ▼                                   │
FastAPI                                  ▼
     │                                FastAPI + LiteLLM
     ▼                                   │
Svelte Dashboard                         ▼
                                      Svelte + Langfuse Observability
```

## Contributing

Want to help implement these features? See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

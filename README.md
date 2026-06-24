# 🧠 LLM Inference API — Kubernetes Autoscaling Demo

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-0.110.0-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/Kubernetes-Minikube-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white" />
  <img src="https://img.shields.io/badge/HPA-CPU%20Autoscaling-FF6F00?style=for-the-badge&logo=kubernetes&logoColor=white" />
  <img src="https://img.shields.io/badge/Grafana-Monitoring-F46800?style=for-the-badge&logo=grafana&logoColor=white" />
  <img src="https://img.shields.io/badge/Locust-Load%20Testing-00B852?style=for-the-badge&logo=python&logoColor=white" />
</p>

<p align="center">
  A production-inspired, containerized <strong>LLM Inference API</strong> built with <strong>FastAPI</strong> and served using <strong>Google Flan-T5-Small</strong>. The entire system is deployed on <strong>Minikube (Kubernetes)</strong> with <strong>Horizontal Pod Autoscaling (HPA)</strong> driven by CPU metrics — and load-tested using <strong>Locust</strong> with real-time observability via <strong>Grafana</strong>.
</p>

---

## 📌 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Build & Push Docker Image](#1-build--push-docker-image)
  - [2. Deploy to Kubernetes](#2-deploy-to-kubernetes)
  - [3. Enable Monitoring (Grafana)](#3-enable-monitoring-grafana)
  - [4. Run Load Test (Locust)](#4-run-load-test-locust)
- [API Reference](#api-reference)
- [Kubernetes Configuration](#kubernetes-configuration)
- [Load Test Results](#load-test-results)
- [Grafana Monitoring Outputs](#grafana-monitoring-outputs)
- [HPA Autoscaling in Action](#hpa-autoscaling-in-action)
- [Key Design Decisions](#key-design-decisions)
- [Research Inspiration](#research-inspiration)
- [License](#license)

---

## Overview

This project demonstrates how to:

- **Serve an LLM inference endpoint** (`google/flan-t5-small`) via FastAPI with millisecond-level latency tracking
- **Containerize** the service with Docker (CPU-only PyTorch, model pre-baked into image)
- **Orchestrate** with Kubernetes (Minikube) using proper resource requests/limits
- **Auto-scale** pods horizontally using Kubernetes HPA (Horizontal Pod Autoscaler) triggered by CPU utilization (50% threshold)
- **Load test** with a realistic spike-traffic Locust scenario (2 → 4 → 6 → 3 users across 4 stages)
- **Monitor** CPU, memory, and pod metrics live on a Grafana dashboard backed by Prometheus

This project is directly inspired by the **DynamoLLM (HPCA 2025)** paper on dynamic, workload-aware LLM scheduling in Kubernetes environments.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT (Locust)                      │
│           Spike: 2 → 4 → 6 → 3 concurrent users            │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP POST /generate
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 kubectl port-forward :8080→:80              │
│                  NodePort Service: llm-api-svc              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 Kubernetes Deployment: llm-api              │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐   │
│  │  Pod (replica │  │  Pod (replica │  │  Pod (replica │   │
│  │      1)       │  │      2)       │  │      3)       │   │
│  │  FastAPI      │  │  FastAPI      │  │  FastAPI      │   │
│  │  Flan-T5-Small│  │  Flan-T5-Small│  │  Flan-T5-Small│  │
│  │  Port: 8000   │  │  Port: 8000   │  │  Port: 8000   │   │
│  └───────────────┘  └───────────────┘  └───────────────┘   │
│                      HPA (1–3 replicas, CPU 50%)            │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│             Prometheus + Grafana (monitoring)               │
│          kubectl port-forward grafana :3000→:80             │
└─────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
llm-api/
│
├── app/
│   └── main.py               # FastAPI app — /generate & /health endpoints
│
├── output/                   # 📸 Captured screenshots of live system
│   ├── Screenshot ... (1).png  # kubectl port-forward for LLM API
│   ├── Screenshot ... (2).png  # kubectl port-forward for Grafana
│   ├── Screenshot ... (3).png  # Locust load test starting (headless)
│   ├── Screenshot ... (4).png  # Grafana CPU usage — spike phase
│   ├── Screenshot ... (5).png  # Locust final results — latency percentiles
│   ├── Screenshot ... (6).png  # Grafana CPU — during active load
│   ├── Screenshot ... (7).png  # Grafana CPU — mid-test
│   ├── Screenshot ... (8).png  # Grafana — per-pod CPU detail (scaled)
│   ├── Screenshot ... (9).png  # Grafana — per-pod CPU detail (continued)
│   ├── Screenshot ... (10).png # HPA watch — replicas scaling 1→3→1
│   └── Screenshot ... (11).png # Grafana — full test CPU lifecycle view
│
├── Dockerfile                # Python 3.11-slim, CPU torch, pre-baked model
├── deployment.yaml           # K8s Deployment + NodePort Service
├── hpa.yaml                  # HPA (minReplicas=1, maxReplicas=3, CPU=50%)
├── locustfile.py             # Spike load test — SpikeShape + NoKeepAlive
├── requirements.txt          # FastAPI, Uvicorn, Transformers, SentencePiece
├── run cmd.txt               # Quick reference for all kubectl + locust cmds
├── llm-k8s-plan.PDF          # Detailed K8s deployment plan
├── DynamoLLM_HPCA2025.pdf    # Research paper reference (DynamoLLM)
└── llm-k8s-vs-dynamollm.pdf  # Comparison: this project vs DynamoLLM
```

---

## Tech Stack

| Layer | Technology | Version / Detail |
|---|---|---|
| **API Framework** | FastAPI | 0.110.0 |
| **ASGI Server** | Uvicorn | 0.29.0 (2 workers) |
| **LLM Model** | Google Flan-T5-Small | via HuggingFace Transformers 4.40.0 |
| **Inference Backend** | PyTorch (CPU) | Downloaded from `whl/cpu` index |
| **Containerization** | Docker | python:3.11-slim base |
| **Orchestration** | Kubernetes (Minikube) | Deployment + NodePort Service |
| **Autoscaling** | Kubernetes HPA | autoscaling/v2, CPU target=50% |
| **Load Testing** | Locust | 2.43.4 — headless + SpikeShape |
| **Monitoring** | Grafana + Prometheus | via Minikube addons |
| **Token Processing** | SentencePiece | For Flan-T5 tokenization |

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed & running
- [Minikube](https://minikube.sigs.k8s.io/docs/start/) installed
- [kubectl](https://kubernetes.io/docs/tasks/tools/) configured
- [Python 3.11+](https://www.python.org/downloads/) with pip
- [Locust](https://locust.io/) (`pip install locust`)
- A Docker Hub account (to push the image)

---

### 1. Build & Push Docker Image

```bash
# Build the image (model is pre-downloaded during build)
docker build -t <your-dockerhub-username>/llm-api:lite .

# Push to Docker Hub
docker push <your-dockerhub-username>/llm-api:lite
```

> 💡 The Dockerfile pre-bakes `google/flan-t5-small` into the image so pods start instantly without downloading the model at runtime.

---

### 2. Deploy to Kubernetes

```bash
# Start Minikube with metrics-server (required for HPA)
minikube start
minikube addons enable metrics-server
minikube addons enable storage-provisioner
minikube addons enable default-storageclass

# Apply the deployment and service
kubectl apply -f deployment.yaml

# Apply the Horizontal Pod Autoscaler
kubectl apply -f hpa.yaml

# Verify everything is running
kubectl get pods
kubectl get svc
kubectl get hpa

# Forward the API to localhost:8080
kubectl port-forward svc/llm-api-svc 8080:80
```

Test the API:

```bash
# Health check
curl http://127.0.0.1:8080/health

# Generate text
curl -X POST http://127.0.0.1:8080/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain AI briefly"}'
```

---

### 3. Enable Monitoring (Grafana)

```bash
# Install Prometheus stack via Helm (if not already)
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack

# Forward Grafana to localhost:3000
kubectl port-forward svc/monitoring-grafana 3000:80

# Open in browser
# URL: http://localhost:3000
# Default credentials: admin / prom-operator
```

Navigate to **Dashboards → Kubernetes → Compute Resources → Pod** to observe CPU metrics per pod in real time.

---

### 4. Run Load Test (Locust)

```bash
# From the project root directory
locust -f locustfile.py --headless --host http://127.0.0.1:8080
```

The `SpikeShape` profile automatically runs:

| Stage | Duration | Concurrent Users | Spawn Rate |
|-------|----------|-----------------|------------|
| 1 | 0–60s | 2 users | 1/sec |
| 2 | 60–120s | 4 users | 2/sec |
| 3 | 120–180s | 6 users | 2/sec |
| 4 | 180–240s | 3 users | 1/sec |

Watch HPA respond in a separate terminal:

```bash
kubectl get hpa -w
```

---

## API Reference

### `POST /generate`

Generate text from a prompt using the Flan-T5-Small model.

**Request body:**

```json
{
  "prompt": "Explain AI briefly"
}
```

**Response:**

```json
{
  "response": "Artificial Intelligence is the simulation of human intelligence...",
  "latency_ms": 1234.56
}
```

| Field | Type | Description |
|---|---|---|
| `prompt` | `string` | Input text prompt |
| `response` | `string` | Model-generated text (max 50 new tokens) |
| `latency_ms` | `float` | End-to-end inference latency in milliseconds |

---

### `GET /health`

Kubernetes liveness/readiness check.

**Response:**

```json
{"status": "ok"}
```

---

## Kubernetes Configuration

### Deployment (`deployment.yaml`)

```yaml
image: krishnad17/llm-api:lite
replicas: 1 (initial — scaled by HPA)
resources:
  requests: cpu=300m, memory=400Mi
  limits:   cpu=500m, memory=700Mi
```

The `imagePullPolicy: IfNotPresent` ensures the pre-baked image is used from Minikube's local cache once loaded.

### HPA (`hpa.yaml`)

```yaml
minReplicas: 1
maxReplicas: 3
target: CPU utilization = 50%
```

When CPU on existing pods exceeds 50%, HPA automatically scales up (to max 3). When load drops, it scales back down to 1 replica — demonstrating real cloud-native elasticity.

---

## Load Test Results

The Locust headless spike test ran for **240 seconds** across 4 stages with the following final results:

| Metric | Value |
|---|---|
| **Total Requests** | 15 |
| **Failures** | 0 (0.00%) |
| **Avg Latency** | ~45,892 ms |
| **Min Latency** | 20,413 ms |
| **Max Latency** | 73,819 ms |
| **Median (P50)** | 49,000 ms |
| **P75** | 66,000 ms |
| **P90** | 70,000 ms |
| **P95** | 74,000 ms |
| **P99** | 74,000 ms |
| **Throughput** | ~0.08–0.10 req/s |

> ⚠️ High latencies (~45s avg) are expected — `google/flan-t5-small` runs on **CPU only** with no GPU acceleration. This accurately simulates a resource-constrained inference environment for autoscaling research purposes.

### Screenshot: Locust Test Results

![Locust test starting — headless mode with 2 users spawning](output/Screenshot%202026-05-12%20121340.png)

![Locust final results — latency percentiles and request summary](output/Screenshot%202026-05-12%20121944.png)

---

## Grafana Monitoring Outputs

### kubectl port-forward Active (LLM API & Grafana)

![kubectl port-forward for LLM API service on port 8080](output/Screenshot%202026-05-12%20121232.png)

*`kubectl port-forward svc/llm-api-svc 8080:80` — active connections handling load test traffic*

![kubectl port-forward for Grafana monitoring on port 3000](output/Screenshot%202026-05-12%20121254.png)

*`kubectl port-forward svc/monitoring-grafana 3000:80` — Grafana dashboard accessible at localhost:3000*

---

### CPU Usage — During Spike Load

![Grafana Kubernetes Compute Resources — CPU spike during load test, reaching 0.14 (peak pod 1)](output/Screenshot%202026-05-12%20121709.png)

*Grafana showing CPU spike at 12:10–12:15, reaching **0.14 cores** (well within 0.5 limit). The HPA triggered at ~249% CPU (relative to 300m request) to scale up replicas.*

![Grafana CPU — multiple pods during active load, 0.460 cores peak](output/Screenshot%202026-05-12%20122057.png)

*During peak load (6 concurrent users), CPU usage hits **0.460 cores** — just under the 0.5 limit, validating the resource limits set in `deployment.yaml`.*

![Grafana CPU — Pod 1 active, Pod 2 near zero (scaled in)](output/Screenshot%202026-05-12%20122138.png)

*Pod distribution during test: primary pod carries inference load (0.154 cores), scale-out pods remain near-idle (0.00277 cores).*

---

### CPU Usage — Per-Pod Detail (Scaled View)

![Grafana detailed per-pod CPU — third replica showing 0.04 cores peak](output/Screenshot%202026-05-12%20122220.png)

*Zoomed Grafana panel showing individual pod CPU: replica 3 peaked at **0.06 cores** and stabilized at **0.04 cores**.*

![Grafana detailed per-pod CPU — additional replicas with 0.0017 and 0.035 cores](output/Screenshot%202026-05-12%20122246.png)

*After scale-up, additional replicas show minimal CPU (0.0017–0.035 cores), confirming load is being distributed.*

---

### Full Test CPU Lifecycle

![Grafana full CPU lifecycle — entire 12:10–12:55 window showing spike, plateau, and scale-down](output/Screenshot%202026-05-12%20125616.png)

*The complete CPU lifecycle: spike to 0.5 cores during load test (12:10–12:25), followed by immediate scale-down to near-zero after Locust stops.*

---

## HPA Autoscaling in Action

![HPA watch output — replicas scaling from 1→3 at 249% CPU, then scaling back to 1](output/Screenshot%202026-05-12%20125524.png)

```
NAME          REFERENCE              TARGETS     MINPODS  MAXPODS  REPLICAS
llm-api-hpa  Deployment/llm-api     249%/50%    1        3        1   → 3
llm-api-hpa  Deployment/llm-api     84%/50%     1        3        3
llm-api-hpa  Deployment/llm-api     25%/50%     1        3        3
llm-api-hpa  Deployment/llm-api     1%/50%      1        3        3   → 2 → 1
```

**Key Observations:**
- CPU spiked to **249% of the 300m request** → HPA immediately scaled to 3 replicas
- After load test completed, CPU dropped to **1–2%** → HPA cooled down and scaled back to 1 replica
- The entire scale-up + scale-down lifecycle completed within the ~240 second test window
- **Zero request failures** throughout the entire test

---

## Key Design Decisions

| Decision | Rationale |
|---|---|
| **Flan-T5-Small (CPU)** | Lightweight enough to run on Minikube without GPU; perfect for autoscaling research |
| **Model pre-baked into Docker image** | Eliminates cold-start model download time, ensuring pods become ready faster |
| **`imagePullPolicy: IfNotPresent`** | Avoids unnecessary Docker Hub pulls in Minikube; uses the local cached image |
| **`NoKeepAliveAdapter` in Locust** | Forces `Connection: close` on every request, preventing HTTP keep-alive from masking true pod-level load distribution |
| **HPA CPU target at 50%** | Conservative threshold ensures scale-up happens before the service becomes saturated, without over-provisioning |
| **2 Uvicorn workers** | Allows 2 concurrent inference requests per pod without multi-process overhead |
| **Resource limits: 500m CPU / 700Mi RAM** | Prevents any single pod from monopolizing the node; aligns with Flan-T5-Small's memory footprint |

---

## Research Inspiration

This project was built with reference to:

- **[DynamoLLM (HPCA 2025)](./DynamoLLM_HPCA2025.pdf)** — A research paper on dynamic, workload-aware LLM scheduling. The paper proposes intelligent autoscaling strategies for heterogeneous GPU clusters serving LLM workloads.
- **[LLM K8s vs DynamoLLM Comparison](./llm-k8s-vs-dynamollm.pdf)** — An analysis comparing this simplified CPU-based Kubernetes setup with the DynamoLLM approach, highlighting differences in scheduling granularity, GPU awareness, and SLO enforcement.
- **[Deployment Plan](./llm-k8s-plan.PDF)** — The original project design document outlining the architecture, objectives, and implementation strategy.

---

## Quick Command Reference

```bash
# Port-forward LLM API
kubectl port-forward svc/llm-api-svc 8080:80

# Port-forward Grafana
kubectl port-forward svc/monitoring-grafana 3000:80

# Watch HPA scaling in real-time
kubectl get hpa -w

# Run headless Locust spike test
locust -f locustfile.py --headless --host http://127.0.0.1:8080

# Health check
curl http://127.0.0.1:8080/health

# Open Grafana
# http://localhost:3000
```

---

## License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ | FastAPI + Kubernetes + Locust + Grafana
</p>

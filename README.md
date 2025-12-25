# 🤖 K8s Events LLM Agent

> **Natural language querying for Kubernetes cluster events powered by LLM**

Ask questions like *"What pods crashed in the last hour?"* or *"Are there any failing deployments?"* and get intelligent, actionable insights from your Kubernetes cluster.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Kubernetes](https://img.shields.io/badge/Kubernetes-1.29+-326CE5.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-ReAct-orange.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)
![AWS](https://img.shields.io/badge/AWS-EKS-FF9900.svg)

---

## 🎯 Overview

This project demonstrates modern **agentic AI patterns** applied to infrastructure observability. Instead of writing complex kubectl commands or parsing logs manually, simply ask:

- *"What pods failed in the last hour?"*
- *"Show me all warning events in the production namespace"*
- *"What's the cluster health status?"*
- *"Are there any resource pressure issues?"*

The agent queries a time-series database of Kubernetes events and uses an LLM to provide contextual, actionable insights.

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   EKS Cluster   │────▶│  Event Collector │────▶│  PostgreSQL RDS │
│   (K8s Events)  │     │  (Runs in EKS)   │     │  (Private VPC)  │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                        ┌──────────────────┐              │
                        │   LangGraph      │◀─────────────┘
                        │   ReAct Agent    │   (via port-forward)
                        └────────┬─────────┘
                                 │
                        ┌────────▼─────────┐
                        │   CLI Interface  │
                        │   (Local)        │
                        └──────────────────┘
```

**Components:**

| Component | Description | Location |
|-----------|-------------|----------|
| **Event Collector** | Watches K8s API, persists events to database | Runs as Pod in EKS |
| **PostgreSQL RDS** | Time-series storage for events | AWS RDS (Private Subnet) |
| **LangGraph Agent** | ReAct agent with database query tools | Local CLI |
| **Terraform** | Infrastructure as Code for AWS resources | `infra/terraform/` |

---

## 📋 Prerequisites

- **Python 3.11+**
- **AWS CLI** configured with credentials
- **Terraform** >= 1.0
- **kubectl**
- **Docker**
- **OpenAI API Key** (or Anthropic)

---

## 🚀 Quick Start

### 1️⃣ Clone & Setup Environment

```bash
git clone https://github.com/Droshow/K8_Events_LLM_Agent.git
cd K8_Events_LLM_Agent

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Deploy Infrastructure (AWS EKS + PostgreSQL)

```bash
cd infra/terraform

# Initialize Terraform
terraform init

# Review the plan
terraform plan -out=tfplan

# Deploy infrastructure (~15 minutes)
terraform apply tfplan
```

This creates:
- ✅ VPC with public/private subnets
- ✅ EKS Cluster (Kubernetes 1.29)
- ✅ PostgreSQL RDS (private subnet)
- ✅ ECR Repository for Docker images
- ✅ Security groups and IAM roles

### 3️⃣ Configure kubectl

```bash
aws eks update-kubeconfig --region us-east-1 --name k8sevents
```

### 4️⃣ Build & Deploy Event Collector

```bash
# Build and push Docker image to ECR
cd infra
chmod +x build-and-push.sh
./build-and-push.sh

# Get database password from Secrets Manager
DB_PASSWORD=$(aws secretsmanager get-secret-value \
  --secret-id k8sevents-db-credentials-v2 \
  --region us-east-1 \
  --query SecretString \
  --output text | jq -r '.password')

# Create Kubernetes namespace and secrets
kubectl create namespace k8s-events-agent

kubectl create secret generic k8s-events-secrets \
  -n k8s-events-agent \
  --from-literal=POSTGRES_PASSWORD="$DB_PASSWORD" \
  --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY"

# Deploy collector
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/rbac.yaml
kubectl apply -f k8s/collector-deployment.yaml

# Verify it's running
kubectl get pods -n k8s-events-agent
kubectl logs -n k8s-events-agent deployment/event-collector -f
```

### 5️⃣ Setup Port-Forward for Local Agent

The PostgreSQL database is in a **private subnet** and not directly accessible. Use port-forwarding:

```bash
# Terminal 1: Create a proxy pod and port-forward
kubectl run postgres-proxy --image=alpine/socat --restart=Never \
  -n k8s-events-agent \
  -- tcp-listen:5432,fork,reuseaddr tcp-connect:<YOUR-RDS-ENDPOINT>:5432

kubectl port-forward -n k8s-events-agent pod/postgres-proxy 5432:5432
```

> 💡 **Tip:** Get your RDS endpoint from Terraform output: `terraform output database_endpoint`

### 6️⃣ Configure Local Environment

Create `.env` file in project root:

```bash
# Database Configuration
DATABASE_TYPE=postgresql
POSTGRES_HOST=localhost  # Via port-forward!
POSTGRES_PORT=5432
POSTGRES_USER=k8sevents
POSTGRES_PASSWORD=<your-db-password>
POSTGRES_DATABASE=k8s_events

# LLM Configuration
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here

# Kubernetes
KUBECONFIG=~/.kube/config
K8S_NAMESPACE=all
```

### 7️⃣ Initialize Database Schema

```bash
source venv/bin/activate
python -m src.database.schema
```

### 8️⃣ Run the Agent! 🎉

```bash
python -m src.agent.cli chat
```

```
╭─────────────────────── Welcome ───────────────────────╮
│ 🤖 K8s Events Agent                                   │
│                                                       │
│ Ask me about your Kubernetes cluster events!          │
│                                                       │
│ Example questions:                                    │
│ • What pods crashed in the last hour?                 │
│ • Show me cluster health status                       │
│ • Are there any failing deployments?                  │
│ • What warnings happened in the production namespace? │
╰───────────────────────────────────────────────────────╯

You: Are there any failing pods?

🤖 Agent: In the last 24 hours, there have been several failing pods...
```

---

## 📁 Project Structure

```
k8_events_llm/
├── src/
│   ├── agent/              # LangGraph ReAct agent
│   │   ├── cli.py          # CLI interface
│   │   └── graph.py        # Agent graph definition
│   ├── collector/          # K8s event collector
│   │   └── main.py         # Event watcher & persister
│   ├── database/           # Database layer
│   │   └── schema.py       # SQLAlchemy models
│   ├── tools/              # Agent tools
│   └── config.py           # Configuration management
├── infra/
│   ├── terraform/          # AWS infrastructure
│   │   ├── eks.tf          # EKS cluster
│   │   ├── database.tf     # PostgreSQL RDS
│   │   ├── vpc.tf          # VPC & networking
│   │   └── ecr.tf          # Container registry
│   ├── k8s/                # Kubernetes manifests
│   │   ├── collector-deployment.yaml
│   │   ├── configmap.yaml
│   │   └── rbac.yaml
│   ├── Dockerfile          # Collector image
│   └── build-and-push.sh   # ECR deployment script
├── tests/                  # Unit & integration tests
├── requirements.txt
└── README.md
```

---

## 🔒 Security Notes

- **RDS is private**: Database is in a private subnet, only accessible from within the VPC
- **Port-forward required**: Local development uses kubectl port-forward for secure tunneling
- **Secrets in AWS**: Database credentials stored in AWS Secrets Manager
- **RBAC**: Collector pod uses minimal required Kubernetes permissions

---

## 🛠️ Terraform Outputs

After deployment, useful outputs:

```bash
cd infra/terraform

terraform output cluster_name        # EKS cluster name
terraform output database_endpoint   # RDS endpoint
terraform output ecr_repository_url  # ECR URL for images
terraform output configure_kubectl   # kubectl configuration command
```

---

## 🧹 Cleanup

To destroy all AWS resources:

```bash
cd infra/terraform
terraform destroy
```

> ⚠️ This will delete the EKS cluster, RDS database, and all associated resources.

---

## 📊 Example Queries

| Query | What it does |
|-------|--------------|
| *"What pods crashed recently?"* | Shows pod failures with reasons |
| *"Show me cluster health"* | Overall health assessment |
| *"Any warnings in kube-system?"* | Namespace-specific events |
| *"What happened in the last hour?"* | Time-based event summary |
| *"Are there resource issues?"* | Memory/CPU pressure analysis |

---

## ✅ Features Implemented

- [x] Project structure and dependencies
- [x] Database schema (PostgreSQL)
- [x] K8s event collector (Dockerized, runs in EKS)
- [x] LangGraph agent with query tools
- [x] CLI interface
- [x] AWS EKS deployment (Terraform)
- [x] ECR container registry
- [x] Secure private database access

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [LangGraph](https://github.com/langchain-ai/langgraph) - Agent framework
- [Kubernetes Python Client](https://github.com/kubernetes-client/python)
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM

---

<p align="center">
  Built with ❤️ and AI assistance
</p>

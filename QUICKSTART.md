# Quick Start Guide

## Prerequisites

- Python 3.11+
- Kubernetes cluster (minikube, kind, or EKS)
- PostgreSQL or ClickHouse database
- OpenAI or Anthropic API key

## Setup

1. **Run the setup script:**
```bash
./setup.sh
```

2. **Activate the virtual environment:**
```bash
source venv/bin/activate
```

3. **Configure your environment:**

Edit `.env` file:
```bash
# Set your LLM API key
OPENAI_API_KEY=sk-your-key-here
# OR
ANTHROPIC_API_KEY=your-key-here

# Set database (for local testing, use PostgreSQL)
DATABASE_TYPE=postgresql
POSTGRES_HOST=localhost
POSTGRES_PASSWORD=your-password
```

4. **Set up a local database (PostgreSQL example):**
```bash
# Using Docker
docker run --name postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=k8s_events \
  -p 5432:5432 \
  -d postgres:16

# Update .env
POSTGRES_PASSWORD=postgres
```

## Running the Agent

### Step 1: Start the Event Collector

In one terminal:
```bash
source venv/bin/activate
python -m src.collector.main
```

This will:
- Connect to your K8s cluster
- Collect existing events
- Watch for new events
- Store them in the database

### Step 2: Query with the Agent

In another terminal:
```bash
source venv/bin/activate
python -m src.agent.cli chat
```

### Example Queries

Once in the chat interface:
```
You: What's the cluster health status?
You: Show me all pod failures in the last hour
You: Are there any errors in the kube-system namespace?
You: What's happening with my deployments?
```

## Using with Minikube

```bash
# Start minikube
minikube start

# Create some test events
kubectl run test-pod --image=nginx
kubectl delete pod test-pod

# Run the collector
python -m src.collector.main
```

## Using with EKS

See [infra/README.md](infra/README.md) for EKS deployment instructions.

## Troubleshooting

**"Could not load kubeconfig"**
- Make sure your kubeconfig is at `~/.kube/config`
- Or set `KUBECONFIG` in `.env`

**"Database connection failed"**
- Check database credentials in `.env`
- Ensure database is running: `docker ps` or check RDS

**"No events found"**
- Make sure the collector is running
- Generate some K8s events: `kubectl run test --image=nginx`

**"LLM API error"**
- Verify your API key in `.env`
- Check you have credits/quota

## Next Steps

1. Deploy to EKS (see `infra/` directory)
2. Add ClickHouse for better performance
3. Customize tools in `src/tools/k8s_tools.py`
4. Add more agent capabilities

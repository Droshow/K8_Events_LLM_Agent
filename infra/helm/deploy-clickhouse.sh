#!/usr/bin/env bash

# Deploy ClickHouse to EKS cluster

set -e

echo "🗄️  Deploying ClickHouse to EKS"
echo "==============================="
echo ""

# Check kubectl context
CONTEXT=$(kubectl config current-context)
echo "Current kubectl context: $CONTEXT"
read -p "Is this the correct cluster? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ Please configure kubectl to point to your EKS cluster"
    exit 1
fi

# Add ClickHouse Helm repo
echo "📦 Adding ClickHouse Helm repository..."
helm repo add clickhouse https://charts.clickhouse.com/
helm repo update
echo ""

# Create namespace
echo "📁 Creating namespace..."
kubectl create namespace k8s-events-agent --dry-run=client -o yaml | kubectl apply -f -
echo ""

# Deploy ClickHouse
echo "🚀 Deploying ClickHouse..."
helm upgrade --install clickhouse clickhouse/clickhouse \
    --namespace k8s-events-agent \
    --values clickhouse-values.yaml \
    --wait \
    --timeout 10m
echo ""

# Wait for pod to be ready
echo "⏳ Waiting for ClickHouse to be ready..."
kubectl wait --for=condition=ready pod \
    -l app.kubernetes.io/name=clickhouse \
    -n k8s-events-agent \
    --timeout=300s
echo ""

# Get service details
echo "📊 ClickHouse Service Details:"
kubectl get svc -n k8s-events-agent -l app.kubernetes.io/name=clickhouse
echo ""

# Get connection info
CLICKHOUSE_SVC=$(kubectl get svc -n k8s-events-agent -l app.kubernetes.io/name=clickhouse -o jsonpath='{.items[0].metadata.name}')
echo "✅ ClickHouse deployed successfully!"
echo ""
echo "Connection details:"
echo "  Host: $CLICKHOUSE_SVC.k8s-events-agent.svc.cluster.local"
echo "  HTTP Port: 8123"
echo "  TCP Port: 9000"
echo ""
echo "To test connection:"
echo "  kubectl run -it --rm clickhouse-client --image=clickhouse/clickhouse-client --restart=Never -- --host=$CLICKHOUSE_SVC.k8s-events-agent.svc.cluster.local"

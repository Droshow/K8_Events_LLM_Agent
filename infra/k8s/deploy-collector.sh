#!/usr/bin/env bash

# Deploy K8s event collector to cluster

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "🚀 Deploying K8s Event Collector"
echo "================================="
echo ""

# Check kubectl context
CONTEXT=$(kubectl config current-context)
echo "Current kubectl context: $CONTEXT"
read -p "Is this the correct cluster? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ Please configure kubectl to point to your EKS cluster"
    exit 1
fi

# Create namespace
echo "📁 Creating namespace..."
kubectl apply -f namespace.yaml
echo ""

# Get database endpoint from Terraform outputs
cd "$PROJECT_ROOT/infra/terraform"
if [ -f "terraform.tfstate" ]; then
    DB_ENDPOINT=$(terraform output -raw database_endpoint 2>/dev/null || echo "")
    if [ -n "$DB_ENDPOINT" ] && [ "$DB_ENDPOINT" != "N/A - using ClickHouse" ]; then
        echo "📊 Found RDS endpoint: $DB_ENDPOINT"
        
        # Update configmap with actual endpoint
        cd "$SCRIPT_DIR"
        sed -i "s/REPLACE_WITH_RDS_ENDPOINT/${DB_ENDPOINT%:*}/g" configmap.yaml
        
        # Get DB password from Secrets Manager
        SECRET_NAME=$(terraform output -raw database_credentials_secret 2>/dev/null || echo "")
        if [ -n "$SECRET_NAME" ]; then
            echo "🔐 Fetching database password from Secrets Manager..."
            DB_PASSWORD=$(aws secretsmanager get-secret-value --secret-id "$SECRET_NAME" --query 'SecretString' --output text | jq -r '.password')
            sed -i "s/REPLACE_WITH_DB_PASSWORD/$DB_PASSWORD/g" configmap.yaml
        fi
    fi
fi

cd "$SCRIPT_DIR"

# Prompt for API keys
echo ""
echo "🔑 API Key Configuration"
echo "-----------------------"
read -p "Enter your OpenAI API key (or press Enter to skip): " OPENAI_KEY
if [ -n "$OPENAI_KEY" ]; then
    sed -i "s/REPLACE_WITH_YOUR_OPENAI_KEY/$OPENAI_KEY/g" configmap.yaml
fi

# Apply RBAC
echo ""
echo "👤 Creating RBAC resources..."
kubectl apply -f rbac.yaml
echo ""

# Apply ConfigMap and Secrets
echo "⚙️  Creating ConfigMap and Secrets..."
kubectl apply -f configmap.yaml
echo ""

# Create ConfigMap with source code
echo "📦 Packaging application source code..."
kubectl create configmap app-source-code \
    --from-file="$PROJECT_ROOT/src" \
    --namespace=k8s-events-agent \
    --dry-run=client -o yaml | kubectl apply -f -
echo ""

# Deploy collector
echo "🚀 Deploying event collector..."
kubectl apply -f collector-deployment.yaml
echo ""

# Wait for deployment
echo "⏳ Waiting for collector to be ready..."
kubectl wait --for=condition=available deployment/event-collector \
    -n k8s-events-agent \
    --timeout=300s
echo ""

# Show status
echo "📊 Deployment Status:"
kubectl get all -n k8s-events-agent
echo ""

echo "✅ Event collector deployed successfully!"
echo ""
echo "To view logs:"
echo "  kubectl logs -f deployment/event-collector -n k8s-events-agent"
echo ""
echo "To check events being collected:"
echo "  kubectl logs deployment/event-collector -n k8s-events-agent --tail=50"

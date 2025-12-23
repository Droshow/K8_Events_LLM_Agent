#!/usr/bin/env bash

# Deploy infrastructure using Terraform

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TERRAFORM_DIR="$SCRIPT_DIR/terraform"

echo "🚀 Deploying K8s Events Agent Infrastructure"
echo "=============================================="
echo ""

# Check prerequisites
command -v terraform >/dev/null 2>&1 || { echo "❌ terraform is required but not installed. Aborting." >&2; exit 1; }
command -v aws >/dev/null 2>&1 || { echo "❌ aws CLI is required but not installed. Aborting." >&2; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl is required but not installed. Aborting." >&2; exit 1; }

echo "✓ Prerequisites check passed"
echo ""

# Navigate to terraform directory
cd "$TERRAFORM_DIR"

# Initialize Terraform
echo "📦 Initializing Terraform..."
terraform init
echo ""

# Validate configuration
echo "✅ Validating Terraform configuration..."
terraform validate
echo ""

# Plan
echo "📋 Planning infrastructure changes..."
terraform plan -out=tfplan
echo ""

# Ask for confirmation
read -p "Do you want to apply these changes? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ Deployment cancelled"
    exit 1
fi

# Apply
echo "🏗️  Applying infrastructure changes..."
terraform apply tfplan
echo ""

# Get outputs
echo "📊 Infrastructure Details:"
echo "========================="
terraform output
echo ""

# Configure kubectl
echo "🔧 Configuring kubectl..."
CLUSTER_NAME=$(terraform output -raw cluster_name)
AWS_REGION=${AWS_REGION:-us-east-1}
aws eks update-kubeconfig --region $AWS_REGION --name $CLUSTER_NAME
echo ""

echo "✅ Infrastructure deployment complete!"
echo ""
echo "Next steps:"
echo "1. Deploy ClickHouse: cd ../helm && ./deploy-clickhouse.sh"
echo "2. Deploy event collector: cd ../k8s && kubectl apply -f ."
echo "3. Update configmap.yaml with RDS endpoint (if using PostgreSQL)"

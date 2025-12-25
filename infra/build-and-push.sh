#!/usr/bin/env bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "🐳 Building and Pushing Event Collector to ECR"
echo "=============================================="
echo ""

# Navigate to terraform directory to get outputs
cd "$SCRIPT_DIR/terraform"

# Get ECR details from terraform
ECR_URL=$(terraform output -raw ecr_repository_url)
ECR_REPO=$(terraform output -raw ecr_repository_name)
AWS_REGION=${AWS_REGION:-us-east-1}
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "📊 ECR Details:"
echo "  Repository: $ECR_REPO"
echo "  URL: $ECR_URL"
echo "  Region: $AWS_REGION"
echo ""

# Login to ECR
echo "🔐 Logging into ECR..."
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
echo ""

# Build Docker image
echo "🏗️  Building Docker image..."
cd "$PROJECT_ROOT"
docker build -f infra/Dockerfile -t k8s-event-collector:latest .
echo ""

# Tag image
echo "🏷️  Tagging image..."
docker tag k8s-event-collector:latest $ECR_URL:latest
docker tag k8s-event-collector:latest $ECR_URL:$(date +%Y%m%d-%H%M%S)
echo ""

# Push to ECR
echo "⬆️  Pushing to ECR..."
docker push $ECR_URL:latest
docker push $ECR_URL:$(date +%Y%m%d-%H%M%S)
echo ""

echo "✅ Successfully pushed to ECR!"
echo ""
echo "📝 To deploy, update your deployment with:"
echo "   image: $ECR_URL:latest"
echo ""
echo "Or run:"
echo "   kubectl set image deployment/event-collector -n k8s-events-agent \\"
echo "     collector=$ECR_URL:latest"

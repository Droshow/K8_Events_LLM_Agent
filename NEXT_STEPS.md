# K8s Events Agent - Next Steps

## ✅ Completed (Dec 23, 2025)

### Infrastructure Deployed
- **EKS Cluster**: `k8sevents` (Kubernetes 1.29)
- **PostgreSQL RDS**: `k8sevents-postgres.ctdagclf6mqj.us-east-1.rds.amazonaws.com:5432`
- **VPC**: `vpc-086415a9ee5f3580a`
- **Region**: us-east-1
- **Database Credentials Secret**: `k8sevents-db-credentials` (AWS Secrets Manager)
- **Cluster Endpoint**: `https://A443245C206F89EF839DB382F09FC878.gr7.us-east-1.eks.amazonaws.com`

### Local Environment
- ✅ Python 3.10.12 virtual environment
- ✅ All dependencies installed
- ✅ kubectl configured and working

---

## 📋 Next Steps (In Order)

### **Step 1: Get Database Credentials**
```bash
# Retrieve database password from AWS Secrets Manager
aws secretsmanager get-secret-value \
  --secret-id k8sevents-db-credentials \
  --region us-east-1 \
  --query SecretString \
  --output text | jq -r '.password'
```

### **Step 2: Update .env File**
Edit `/home/devsbridge/Work/k8_events_llm/.env`:

```bash
# Database Configuration (REQUIRED)
DATABASE_TYPE=postgresql
POSTGRES_HOST=k8sevents-postgres.ctdagclf6mqj.us-east-1.rds.amazonaws.com
POSTGRES_PORT=5432
POSTGRES_USER=k8sevents
POSTGRES_PASSWORD=<password-from-secrets-manager>
POSTGRES_DATABASE=k8s_events

# LLM Configuration (REQUIRED - add your key)
LLM_PROVIDER=openai  # or anthropic
OPENAI_API_KEY=sk-your-key-here
# OR
ANTHROPIC_API_KEY=your-key-here

# Kubernetes (already configured)
KUBECONFIG=~/.kube/config
K8S_NAMESPACE=default
```

### **Step 3: Initialize Database Schema**
```bash
cd /home/devsbridge/Work/k8_events_llm
source venv/bin/activate

# Create database tables
python -m src.database.schema
```

### **Step 4: Test Event Collector Locally**
```bash
# Run collector (connects to EKS cluster and RDS)
python -m src.collector.main

# In another terminal, generate test events:
kubectl run test-nginx --image=nginx
kubectl delete pod test-nginx
kubectl run failing-pod --image=invalid-image-name

# Check if events are being collected
```

### **Step 5: Test Agent Locally**
```bash
# Make sure collector is running and has collected some events
source venv/bin/activate
python -m src.agent.cli chat

# Try queries like:
# - "What pods crashed recently?"
# - "Show me all events in the last hour"
# - "Are there any failing deployments?"
```

### **Step 6: Build & Deploy Collector to EKS**
```bash
# Build Docker image
cd /home/devsbridge/Work/k8_events_llm
docker build -t k8s-event-collector:latest -f Dockerfile.collector .

# Tag and push to ECR (create ECR repo first)
aws ecr create-repository --repository-name k8s-event-collector --region us-east-1
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 961477247679.dkr.ecr.us-east-1.amazonaws.com
docker tag k8s-event-collector:latest 961477247679.dkr.ecr.us-east-1.amazonaws.com/k8s-event-collector:latest
docker push 961477247679.dkr.ecr.us-east-1.amazonaws.com/k8s-event-collector:latest

# Deploy to EKS
kubectl apply -f infra/k8s/namespace.yaml
kubectl apply -f infra/k8s/rbac.yaml
kubectl apply -f infra/k8s/configmap.yaml
kubectl apply -f infra/k8s/collector-deployment.yaml
```

### **Step 7: Verify Deployment**
```bash
# Check collector pods
kubectl get pods -n k8s-events

# Check logs
kubectl logs -n k8s-events -l app=event-collector -f

# Verify database has events
# Use psql or database query tool to check events table
```

---

## 🔧 Quick Reference Commands

### Kubernetes Access
```bash
# Configure kubectl
aws eks update-kubeconfig --region us-east-1 --name k8sevents

# Check cluster
kubectl get nodes
kubectl get pods -A
```

### Database Access
```bash
# Get DB password
aws secretsmanager get-secret-value \
  --secret-id k8sevents-db-credentials \
  --region us-east-1 \
  --query SecretString --output text | jq

# Connect to database (example)
psql -h k8sevents-postgres.ctdagclf6mqj.us-east-1.rds.amazonaws.com \
     -U k8sevents -d k8s_events
```

### Terraform
```bash
cd /home/devsbridge/Work/k8_events_llm/infra/terraform

# Show outputs
terraform output

# Destroy (when done testing)
terraform destroy -var="cluster_name=k8sevents" -var="database_type=postgresql"
```

---

## 📝 Notes

- **Cluster Version**: Currently 1.29, can upgrade incrementally to 1.30, 1.31
- **Database**: PostgreSQL 16 on db.t3.small with 20GB storage
- **Node Group**: 2 t3.small instances (can scale 1-3)
- **Local PostgreSQL**: Still running in Docker (can be stopped)

---

## 🎯 Success Criteria

- [ ] Collector running and capturing events
- [ ] Events stored in RDS database
- [ ] Agent can query events via natural language
- [ ] LLM responses are accurate and helpful

---

## 💰 Cost Awareness

Remember to destroy resources when done testing:
```bash
cd /home/devsbridge/Work/k8_events_llm/infra/terraform
terraform destroy -var="cluster_name=k8sevents" -var="database_type=postgresql" -auto-approve
```

**Estimated hourly cost**: ~$0.30/hour (EKS + RDS + EC2)

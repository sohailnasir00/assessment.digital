# Containerized API on AWS ECS

Flask API running on ECS Fargate with Terraform.

## Architecture

- VPC with public/private subnets (2 AZs)
- Network Load Balancer (public subnets)
- ECS Fargate tasks (private subnets)
- Auto-scaling: 2-4 tasks based on CPU/memory
- VPC endpoints for ECR and CloudWatch
- Container runs as non-root user

## Prerequisites

- Docker
- AWS CLI configured
- Terraform 1.0+

## Quick Deploy

```bash
# 1. Configure Terraform
cd infra
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values

# 2. Deploy infrastructure
terraform init
terraform plan
terraform apply

# 3. Build and push image
cd ..
./scripts/build-and-push.sh 1.0.0

# 4. Update terraform.tfvars with your ECR image URL, then:
cd infra
terraform apply
```

## Local Testing

```bash
docker build -t containerized-api .
docker run -p 8080:8080 containerized-api
curl http://localhost:8080/health

# Verify non-root user
docker exec <your cnotainer id> whoami  # Should output: appuser
```

## How Non-Root User Setup Works

The Dockerfile:
1. Creates `appuser` (UID 1000)
2. Installs dependencies as root
3. Changes file ownership to `appuser`
4. Switches to `appuser` before CMD
5. Runs gunicorn as non-root

## Request Flow

1. Internet → NLB (port 80)
2. NLB health checks `/health` endpoint
3. Routes to healthy ECS task (port 8080)
4. Task processes request
5. Logs to CloudWatch via VPC endpoint

## Security

- ECS tasks in private subnets (no direct internet)
- Security groups: NLB accepts all, tasks only accept from NLB
- Container runs as non-root
- VPC endpoints for private AWS service access

**Secrets Management:**
- Use AWS Secrets Manager or Parameter Store
- Uncomment secrets section in `infra/ecs.tf`
- Task execution role already has permissions

## CloudWatch Logs

```bash
aws logs tail /ecs/containerized-api-dev --follow
```
## Cost
- 160 -200 usd$


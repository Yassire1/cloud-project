# Deployment Guide

This guide covers deploying the Medical Ordonnance Explainer to Azure using Infrastructure as Code.

## Prerequisites

- Azure CLI installed
- Docker installed
- Azure subscription (Azure for Students or Pay-As-You-Go)
- Project code cloned locally

## Quick Deployment (Automated)

### 1. Login to Azure

```bash
az login
```

### 2. Set Variables

```bash
# Configuration
$RESOURCE_GROUP="ordonnance-rg"
$LOCATION="westeurope"
$STORAGE_ACCOUNT="cloudprojectstrgXXXX"  # Replace XXXX
$CONTAINER_NAME="prescriptions"
$OPENAI_NAME="cloud-project-openai"
$REGISTRY_NAME="cloudprojectacrXXXX"  # Replace XXXX
$ENVIRONMENT="ordonnance-env"
```

### 3. Create Resource Group

```bash
az group create --name $RESOURCE_GROUP --location $LOCATION
```

### 4. Create Storage Account

```bash
# Create storage account
az storage account create `
  --name $STORAGE_ACCOUNT `
  --resource-group $RESOURCE_GROUP `
  --location $LOCATION `
  --sku Standard_LRS

# Create container
az storage container create `
  --name $CONTAINER_NAME `
  --account-name $STORAGE_ACCOUNT `
  --public-access off

# Get connection string
$STORAGE_CONNECTION_STRING = az storage account show-connection-string `
  --name $STORAGE_ACCOUNT `
  --resource-group $RESOURCE_GROUP `
  --query connectionString -o tsv

echo $STORAGE_CONNECTION_STRING
```

### 5. Create Azure OpenAI Service

```bash
# Create resource
az cognitiveservices account create `
  --name $OPENAI_NAME `
  --resource-group $RESOURCE_GROUP `
  --location swedencentral `
  --kind OpenAI `
  --sku S0

# Deploy GPT-4o model (via Portal - CLI doesn't support Foundry yet)
# 1. Go to Azure Portal
# 2. Navigate to your OpenAI resource
# 3. Click "Explore Foundry portal"
# 4. Create deployment: gpt-4o

# Get API key and endpoint
$OPENAI_KEY = az cognitiveservices account keys list `
  --name $OPENAI_NAME `
  --resource-group $RESOURCE_GROUP `
  --query key1 -o tsv

$OPENAI_ENDPOINT = az cognitiveservices account show `
  --name $OPENAI_NAME `
  --resource-group $RESOURCE_GROUP `
  --query properties.endpoint -o tsv

echo "Key: $OPENAI_KEY"
echo "Endpoint: $OPENAI_ENDPOINT"
```

### 6. Create Container Registry

```bash
# Create registry
az acr create `
  --name $REGISTRY_NAME `
  --resource-group $RESOURCE_GROUP `
  --location $LOCATION `
  --sku Basic `
  --admin-enabled true

# Get credentials
$ACR_USERNAME = az acr credential show `
  --name $REGISTRY_NAME `
  --query username -o tsv

$ACR_PASSWORD = az acr credential show `
  --name $REGISTRY_NAME `
  --query passwords[0].value -o tsv

echo "Registry: $REGISTRY_NAME.azurecr.io"
echo "Username: $ACR_USERNAME"
```

### 7. Build and Push Docker Images

```bash
# Login to registry
az acr login --name $REGISTRY_NAME

# Build and push API
cd services/api
docker build -t $REGISTRY_NAME.azurecr.io/api:latest .
docker push $REGISTRY_NAME.azurecr.io/api:latest

# Build and push AI
cd ../ai
docker build -t $REGISTRY_NAME.azurecr.io/ai:latest .
docker push $REGISTRY_NAME.azurecr.io/ai:latest

# Build and push Frontend
cd ../../frontend
docker build -t $REGISTRY_NAME.azurecr.io/frontend:latest .
docker push $REGISTRY_NAME.azurecr.io/frontend:latest

cd ..
```

### 8. Create Container Apps Environment

```bash
# Install Container Apps extension
az extension add --name containerapp --upgrade

# Create environment
az containerapp env create `
  --name $ENVIRONMENT `
  --resource-group $RESOURCE_GROUP `
  --location $LOCATION
```

### 9. Deploy AI Service

```bash
az containerapp create `
  --name ai-app `
  --resource-group $RESOURCE_GROUP `
  --environment $ENVIRONMENT `
  --image $REGISTRY_NAME.azurecr.io/ai:latest `
  --registry-server $REGISTRY_NAME.azurecr.io `
  --registry-username $ACR_USERNAME `
  --registry-password $ACR_PASSWORD `
  --target-port 8001 `
  --ingress external `
  --cpu 0.5 --memory 1.0Gi `
  --env-vars `
    AZURE_OPENAI_API_KEY=$OPENAI_KEY `
    AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT `
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o

# Get AI service URL
$AI_SERVICE_URL = az containerapp show `
  --name ai-app `
  --resource-group $RESOURCE_GROUP `
  --query properties.configuration.ingress.fqdn -o tsv

echo "AI Service URL: https://$AI_SERVICE_URL"
```

### 10. Deploy API Service

```bash
az containerapp create `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --environment $ENVIRONMENT `
  --image $REGISTRY_NAME.azurecr.io/api:latest `
  --registry-server $REGISTRY_NAME.azurecr.io `
  --registry-username $ACR_USERNAME `
  --registry-password $ACR_PASSWORD `
  --target-port 8000 `
  --ingress external `
  --cpu 0.5 --memory 1.0Gi `
  --env-vars `
    AZURE_STORAGE_CONNECTION_STRING="$STORAGE_CONNECTION_STRING" `
    AZURE_STORAGE_CONTAINER_NAME=$CONTAINER_NAME `
    AZURE_OPENAI_API_KEY=$OPENAI_KEY `
    AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT `
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o `
    AI_SERVICE_URL=https://$AI_SERVICE_URL `
    SECRET_KEY="change-this-in-production" `
    ALGORITHM=HS256 `
    ACCESS_TOKEN_EXPIRE_MINUTES=60

# Get API URL
$API_URL = az containerapp show `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --query properties.configuration.ingress.fqdn -o tsv

echo "API URL: https://$API_URL"
```

### 11. Update Frontend and Deploy

Before deploying frontend, update `API_URL` in `frontend/app.js`:

```javascript
const API_URL = 'https://$API_URL';  // Replace with actual API URL
```

Then build and push:

```bash
cd frontend
docker build -t $REGISTRY_NAME.azurecr.io/frontend:latest .
docker push $REGISTRY_NAME.azurecr.io/frontend:latest
```

Deploy:

```bash
az containerapp create `
  --name frontend-app `
  --resource-group $RESOURCE_GROUP `
  --environment $ENVIRONMENT `
  --image $REGISTRY_NAME.azurecr.io/frontend:latest `
  --registry-server $REGISTRY_NAME.azurecr.io `
  --registry-username $ACR_USERNAME `
  --registry-password $ACR_PASSWORD `
  --target-port 80 `
  --ingress external `
  --cpu 0.25 --memory 0.5Gi

# Get Frontend URL
$FRONTEND_URL = az containerapp show `
  --name frontend-app `
  --resource-group $RESOURCE_GROUP `
  --query properties.configuration.ingress.fqdn -o tsv

echo "🚀 Application deployed!"
echo "Frontend: https://$FRONTEND_URL"
echo "API: https://$API_URL"
echo "AI Service: https://$AI_SERVICE_URL"
```

---

## Manual Deployment (Portal)

See [PORTAL_SETUP_GUIDE.md](PORTAL_SETUP_GUIDE.md) for step-by-step instructions using the Azure Portal web interface.

---

## CI/CD with GitHub Actions

### 1. Setup GitHub Secrets

In your GitHub repository, go to **Settings → Secrets and variables → Actions** and add:

- `AZURE_CREDENTIALS` - Service principal JSON
- `ACR_USERNAME` - Container registry username
- `ACR_PASSWORD` - Container registry password
- `AZURE_STORAGE_CONNECTION_STRING`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_ENDPOINT`

### 2. Create Service Principal

```bash
az ad sp create-for-rbac `
  --name "github-actions-sp" `
  --role contributor `
  --scopes /subscriptions/{subscription-id}/resourceGroups/$RESOURCE_GROUP `
  --sdk-auth
```

Copy the JSON output to `AZURE_CREDENTIALS` secret.

### 3. Workflow Triggers

The GitHub Actions workflows in `.github/workflows/` will:
- Build on every push
- Deploy to staging on `develop` branch
- Deploy to production on `main` branch

---

## Update Deployment

### Update a Single Service

```bash
# Rebuild image
cd services/api
docker build -t $REGISTRY_NAME.azurecr.io/api:latest .
docker push $REGISTRY_NAME.azurecr.io/api:latest

# Update container app
az containerapp update `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --image $REGISTRY_NAME.azurecr.io/api:latest
```

### Update Environment Variables

```bash
az containerapp update `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --set-env-vars NEW_VAR=value
```

---

## Monitoring

### View Logs

```bash
# API logs
az containerapp logs show `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --tail 100

# Follow logs
az containerapp logs show `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --follow
```

### View Metrics

```bash
az monitor metrics list `
  --resource /subscriptions/{subscription-id}/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.App/containerApps/api-app `
  --metric Requests
```

---

## Scaling

### Manual Scaling

```bash
az containerapp update `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --min-replicas 2 `
  --max-replicas 10
```

### Auto-Scaling Rules

```bash
az containerapp update `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --scale-rule-name http-rule `
  --scale-rule-type http `
  --scale-rule-http-concurrency 50
```

---

## Backup & Disaster Recovery

### Backup Configuration

1. **Code**: Version controlled in GitHub
2. **Infrastructure**: Export ARM templates
3. **Data**: Storage account geo-redundancy (upgrade to GRS)

### Export ARM Template

```bash
az group export `
  --name $RESOURCE_GROUP `
  --output-file infra-backup.json
```

---

## Cleanup

### Delete Everything

```bash
az group delete --name $RESOURCE_GROUP --yes --no-wait
```

### Delete Specific Resources

```bash
# Delete container app
az containerapp delete --name api-app --resource-group $RESOURCE_GROUP --yes

# Delete storage account
az storage account delete --name $STORAGE_ACCOUNT --resource-group $RESOURCE_GROUP --yes
```

---

## Troubleshooting

### Container App Not Starting

```bash
# Check revision status
az containerapp revision list `
  --name api-app `
  --resource-group $RESOURCE_GROUP

# View logs
az containerapp logs show `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --tail 50
```

### Image Pull Errors

```bash
# Verify registry credentials
az acr credential show --name $REGISTRY_NAME

# Test login
az acr login --name $REGISTRY_NAME
```

### Environment Variable Issues

```bash
# List current env vars
az containerapp show `
  --name api-app `
  --resource-group $RESOURCE_GROUP `
  --query properties.template.containers[0].env
```

---

## Best Practices

1. **Use Azure Key Vault** for secrets in production
2. **Enable Application Insights** for monitoring
3. **Set up auto-scaling** based on traffic
4. **Use staging slots** for zero-downtime deployments
5. **Implement health checks** for all services
6. **Enable HTTPS only** (default with Container Apps)
7. **Use managed identities** instead of connection strings (when possible)
8. **Tag resources** for cost tracking
9. **Set up alerts** for critical metrics
10. **Regular backups** of configuration

---

## Cost Management

### View Costs

```bash
az consumption usage list `
  --start-date 2024-02-01 `
  --end-date 2024-02-28 `
  --query "[?contains(instanceName,'$RESOURCE_GROUP')]"
```

### Set Budget Alerts

1. Go to **Cost Management + Billing** in portal
2. Create budget for resource group
3. Set alert at 80% and 100%

---

## Security Hardening

1. **Enable Defender for Cloud**
2. **Use private endpoints** for storage
3. **Implement WAF** (Web Application Firewall)
4. **Enable diagnostic logs**
5. **Rotate keys regularly**
6. **Use managed identities**
7. **Implement network security groups**

---

**Deployment complete!** Your application is now live on Azure.

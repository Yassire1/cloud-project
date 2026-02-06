# Azure Infrastructure Setup

## Prerequisites

- Azure CLI installed and logged in
- Azure subscription with permissions to create resources
- Resource group created

## Resources to Create

### 1. Resource Group

```bash
az group create \
  --name ordonnance-rg \
  --location westeurope
```

### 2. Azure Container Registry (ACR)

```bash
az acr create \
  --resource-group ordonnance-rg \
  --name ordonnanceacr \
  --sku Basic \
  --admin-enabled true
```

### 3. Azure Storage Account

```bash
az storage account create \
  --name ordonnancestorage \
  --resource-group ordonnance-rg \
  --location westeurope \
  --sku Standard_LRS

az storage container create \
  --name ordonnances \
  --account-name ordonnancestorage \
  --public-access off
```

Get connection string:
```bash
az storage account show-connection-string \
  --name ordonnancestorage \
  --resource-group ordonnance-rg \
  --query connectionString \
  --output tsv
```

### 4. Azure OpenAI

```bash
az cognitiveservices account create \
  --name ordonnance-openai \
  --resource-group ordonnance-rg \
  --location eastus \
  --kind OpenAI \
  --sku S0

az cognitiveservices account deployment create \
  --name ordonnance-openai \
  --resource-group ordonnance-rg \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version "2024-05-13" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name Standard
```

Get endpoint and key:
```bash
az cognitiveservices account show \
  --name ordonnance-openai \
  --resource-group ordonnance-rg \
  --query properties.endpoint \
  --output tsv

az cognitiveservices account keys list \
  --name ordonnance-openai \
  --resource-group ordonnance-rg \
  --query key1 \
  --output tsv
```

### 5. Application Insights

```bash
az monitor app-insights component create \
  --app ordonnance-insights \
  --location westeurope \
  --resource-group ordonnance-rg \
  --application-type web
```

Get instrumentation key:
```bash
az monitor app-insights component show \
  --app ordonnance-insights \
  --resource-group ordonnance-rg \
  --query instrumentationKey \
  --output tsv
```

### 6. Container Apps Environment

```bash
az containerapp env create \
  --name ordonnance-env \
  --resource-group ordonnance-rg \
  --location westeurope
```

### 7. Container Apps

Build and push images to ACR:
```bash
az acr login --name ordonnanceacr

docker build -t ordonnanceacr.azurecr.io/ai-service:latest ./services/ai
docker push ordonnanceacr.azurecr.io/ai-service:latest

docker build -t ordonnanceacr.azurecr.io/api-service:latest ./services/api
docker push ordonnanceacr.azurecr.io/api-service:latest
```

Create AI service:
```bash
az containerapp create \
  --name ai-service \
  --resource-group ordonnance-rg \
  --environment ordonnance-env \
  --image ordonnanceacr.azurecr.io/ai-service:latest \
  --target-port 8000 \
  --ingress external \
  --registry-server ordonnanceacr.azurecr.io \
  --registry-username <ACR_USERNAME> \
  --registry-password <ACR_PASSWORD> \
  --secrets azure-openai-key=<OPENAI_KEY> \
  --env-vars \
    AZURE_OPENAI_ENDPOINT=<OPENAI_ENDPOINT> \
    AZURE_OPENAI_API_KEY=secretref:azure-openai-key \
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
```

Create API service:
```bash
az containerapp create \
  --name api-service \
  --resource-group ordonnance-rg \
  --environment ordonnance-env \
  --image ordonnanceacr.azurecr.io/api-service:latest \
  --target-port 8000 \
  --ingress external \
  --registry-server ordonnanceacr.azurecr.io \
  --registry-username <ACR_USERNAME> \
  --registry-password <ACR_PASSWORD> \
  --secrets \
    storage-connection-string=<STORAGE_CONNECTION_STRING> \
    jwt-secret=<GENERATE_RANDOM_KEY> \
  --env-vars \
    AZURE_STORAGE_CONNECTION_STRING=secretref:storage-connection-string \
    AZURE_STORAGE_CONTAINER_NAME=ordonnances \
    JWT_SECRET_KEY=secretref:jwt-secret \
    JWT_ALGORITHM=HS256 \
    JWT_EXPIRATION_HOURS=1 \
    AI_SERVICE_URL=https://<AI_SERVICE_URL> \
    DEMO_USERNAME=demo \
    DEMO_PASSWORD=demo123
```

### 8. Static Web App (Frontend)

```bash
az staticwebapp create \
  --name ordonnance-frontend \
  --resource-group ordonnance-rg \
  --location westeurope \
  --source https://github.com/<YOUR_USERNAME>/<YOUR_REPO> \
  --branch main \
  --app-location "/frontend" \
  --api-location "" \
  --output-location "/"
```

## Environment Variables Summary

Create `.env` files for local development:

**services/ai/.env**:
```
AZURE_OPENAI_ENDPOINT=<from Azure>
AZURE_OPENAI_API_KEY=<from Azure>
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

**services/api/.env**:
```
AZURE_STORAGE_CONNECTION_STRING=<from Azure>
AZURE_STORAGE_CONTAINER_NAME=ordonnances
JWT_SECRET_KEY=<generate random string>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1
AI_SERVICE_URL=http://localhost:8001
DEMO_USERNAME=demo
DEMO_PASSWORD=demo123
```

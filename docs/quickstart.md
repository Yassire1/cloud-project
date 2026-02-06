# Quick Start Guide

## Prerequisites Checklist

- [ ] Docker Desktop installed and running
- [ ] Python 3.11+ installed
- [ ] Azure CLI installed (`az --version`)
- [ ] Azure account with active subscription
- [ ] Git installed
- [ ] GitHub account (for CI/CD)

## Local Testing (20 minutes)

### 1. Set Up Environment Variables

```bash
cd services/ai
cp .env.example .env
```

Edit `services/ai/.env`:
```
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

```bash
cd ../api
cp .env.example .env
```

Edit `services/api/.env`:
```
AZURE_STORAGE_CONNECTION_STRING=your-connection-string
AZURE_STORAGE_CONTAINER_NAME=ordonnances
JWT_SECRET_KEY=your-super-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1
AI_SERVICE_URL=http://ai:8000
DEMO_USERNAME=demo
DEMO_PASSWORD=demo123
```

### 2. Create Azure OpenAI Resource (Minimum Required)

For local testing, you only need Azure OpenAI:

```bash
az login

az group create --name ordonnance-test-rg --location eastus

az cognitiveservices account create \
  --name ordonnance-openai-test \
  --resource-group ordonnance-test-rg \
  --location eastus \
  --kind OpenAI \
  --sku S0

az cognitiveservices account deployment create \
  --name ordonnance-openai-test \
  --resource-group ordonnance-test-rg \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version "2024-05-13" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name Standard
```

Get credentials:
```bash
az cognitiveservices account show \
  --name ordonnance-openai-test \
  --resource-group ordonnance-test-rg \
  --query properties.endpoint

az cognitiveservices account keys list \
  --name ordonnance-openai-test \
  --resource-group ordonnance-test-rg \
  --query key1
```

### 3. Create Storage Account (Local Testing)

```bash
az storage account create \
  --name ordonnancetest \
  --resource-group ordonnance-test-rg \
  --location eastus \
  --sku Standard_LRS

az storage container create \
  --name ordonnances \
  --account-name ordonnancetest

az storage account show-connection-string \
  --name ordonnancetest \
  --resource-group ordonnance-test-rg
```

### 4. Run Application

```bash
docker compose up --build
```

Wait for all services to start (30-60 seconds).

### 5. Test the Application

1. Open browser: http://localhost:3000
2. Login: `demo` / `demo123`
3. Upload a sample PDF or image
4. View extraction results

### 6. Test API Endpoints

```bash
curl http://localhost:8000/health
curl http://localhost:8001/health

curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"demo123"}'
```

## Azure Production Deployment (60-90 minutes)

### Step 1: Create All Resources

Follow [infra/README.md](../infra/README.md) to create:
- Resource Group
- Container Registry
- Storage Account
- Azure OpenAI
- Application Insights
- Container Apps Environment

### Step 2: Build and Push Images

```bash
az acr login --name ordonnanceacr

docker build -t ordonnanceacr.azurecr.io/ai-service:latest ./services/ai
docker push ordonnanceacr.azurecr.io/ai-service:latest

docker build -t ordonnanceacr.azurecr.io/api-service:latest ./services/api
docker push ordonnanceacr.azurecr.io/api-service:latest
```

### Step 3: Deploy Container Apps

See detailed commands in [infra/README.md](../infra/README.md).

### Step 4: Set Up CI/CD

1. Create GitHub repository
2. Push code:
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

3. Create Azure service principal:
```bash
az ad sp create-for-rbac --name "ordonnance-github" \
  --role contributor \
  --scopes /subscriptions/SUBSCRIPTION_ID/resourceGroups/ordonnance-rg \
  --sdk-auth
```

4. Add to GitHub Secrets as `AZURE_CREDENTIALS`

5. Push again to trigger deployment:
```bash
git push origin main
```

### Step 5: Deploy Frontend

Use Azure Static Web Apps CLI or portal deployment.

## Troubleshooting

### Docker Issues

```bash
docker compose down -v
docker compose up --build
```

### Azure OpenAI Not Working

Check deployment status:
```bash
az cognitiveservices account deployment list \
  --name ordonnance-openai-test \
  --resource-group ordonnance-test-rg
```

### Storage Connection Failed

Verify connection string:
```bash
az storage account show-connection-string \
  --name ordonnancetest \
  --resource-group ordonnance-test-rg
```

### Container App Not Starting

Check logs:
```bash
az containerapp logs show \
  --name api-service \
  --resource-group ordonnance-rg \
  --tail 50
```

## Testing Checklist

- [ ] Health endpoints respond (API and AI)
- [ ] Login works with demo credentials
- [ ] PDF upload succeeds
- [ ] Image upload succeeds
- [ ] Extraction returns structured data
- [ ] Plain explanation displays
- [ ] Warnings show when present
- [ ] Disclaimer always visible
- [ ] Files expire after 1 hour
- [ ] CI pipeline passes
- [ ] CD pipeline deploys successfully

## Next Steps

1. [ ] Test with real ordonnance samples
2. [ ] Customize frontend styling
3. [ ] Add more authentication options
4. [ ] Configure monitoring dashboards
5. [ ] Set up alerts in Application Insights
6. [ ] Add rate limiting
7. [ ] Enable CORS properly for production
8. [ ] Set up custom domain
9. [ ] Add SSL certificate
10. [ ] Prepare demo for professor

## Time Estimates

- Local setup and testing: **20-30 minutes**
- Azure resource creation: **30-45 minutes**
- CI/CD setup: **15-20 minutes**
- Testing and debugging: **30-60 minutes**
- **Total: ~2-3 hours** (with Azure resources already provisioned)

## Cost Estimates (Per Month)

- Azure OpenAI: ~$20-50 (depends on usage)
- Container Apps: ~$10-30 (Basic tier)
- Storage: ~$1-5 (small files, 1-hour retention)
- Container Registry: ~$5 (Basic)
- Application Insights: ~$5-10
- **Total: ~$40-100/month** for moderate usage

For class demo, you can delete resources immediately after presentation.

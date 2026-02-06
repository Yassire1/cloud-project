# Complete Project Guide: Local Test → Cloud Deploy

This guide takes advantage of your installed tools (Docker, Python, Node.js) to:
1.  **Test everything locally** on your computer.
2.  **Deploy to Azure** once you confirm it works.

---

## ⚠️ Critical Step 0: Fix Your Configuration

Before doing anything, we must ensure your secrets are correct.

1.  **Check Storage Connection String**:
    *   Open `services/api/.env`.
    *   The `AZURE_STORAGE_CONNECTION_STRING` **MUST** start with `DefaultEndpointsProtocol=https;...`.
    *   If it looks like a short random code (e.g., `70MsF...`), it is arguably the wrong key. Go to Azure Portal → Storage Account → Access Keys → **Connection String**.

2.  **Check OpenAI Keys**:
    *   Ensure `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_ENDPOINT` are set in both `.env` files.

---

## Phase 1: Local Testing (Run on your Laptop)

Since you have Docker installed, we can run the whole app locally with one command.

### 1. Build and Run
Open your terminal in the project folder and run:

```powershell
docker-compose up --build
```

*What this does:*
*   Builds the API, AI, and Frontend containers using your local code.
*   Creates a network connecting them.
*   Starts them on your local ports.

### 2. Verify it works
1.  Open your browser to: `http://localhost:3000`
2.  Login with:
    *   Username: `patient`
    *   Password: `demo123`
3.  **Test Upload**: Upload a prescription.
    *   If it works here, your keys (`.env`) are correct and the code is solid.
    *   If it fails, check the terminal logs for errors (e.g., "Authentication failed").

### 3. Stop Local Server
Press `Ctrl+C` in the terminal to stop the containers.

---

## Phase 2: Push Images to Cloud

Now that we know the code works, we send the "Docker Images" to your Azure Container Registry (ACR).

### 1. Login to Azure Registry
```powershell
# Replace with your actual registry name
$ACR_NAME = "cloudprojectacrXXXX" 

docker login "$ACR_NAME.azurecr.io"
# Enter Username/Password from Azure Portal (Access Keys)
```

### 2. Build & Push API
```powershell
# Switch to API directory
cd services/api

# Build for cloud
docker build -t "$ACR_NAME.azurecr.io/api:latest" .

# Upload
docker push "$ACR_NAME.azurecr.io/api:latest"
```

### 3. Build & Push AI
```powershell
cd ../ai
docker build -t "$ACR_NAME.azurecr.io/ai:latest" .
docker push "$ACR_NAME.azurecr.io/ai:latest"
```

---

## Phase 3: Create Cloud Infrastructure

We will create the hosting environment (Container Apps).

### 1. Set Configuration Variables
Run this in PowerShell (Update with your specific values):
```powershell
$RG_NAME = "ordonnance-rg"
$ENV_NAME = "ordonnance-env"
$LOCATION = "westeurope"      # or eastus
$ACR_NAME = "cloudprojectacrXXXX" 
```

### 2. Create Environment
```powershell
az containerapp env create `
  --name $ENV_NAME `
  --resource-group $RG_NAME `
  --location $LOCATION
```

---

## Phase 4: Deploy Backend Services

### 1. Deploy AI Service
```powershell
# Retrieve keys from your local .env or paste them here
$AI_KEY = "your_openai_key"
$AI_ENDPOINT = "your_openai_endpoint"

az containerapp create `
  --name ai-app `
  --resource-group $RG_NAME `
  --environment $ENV_NAME `
  --image "$ACR_NAME.azurecr.io/ai:latest" `
  --target-port 8001 `
  --ingress external `
  --env-vars `
    AZURE_OPENAI_API_KEY=$AI_KEY `
    AZURE_OPENAI_ENDPOINT=$AI_ENDPOINT `
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
```

### 2. Get AI URL
```powershell
$AI_URL = "https://" + (az containerapp show --name ai-app --resource-group $RG_NAME --query properties.configuration.ingress.fqdn -o tsv)
Write-Host "AI URL: $AI_URL"
```

### 3. Deploy API Service
```powershell
$STORAGE_STR = "your_long_storage_connection_string"

az containerapp create `
  --name api-app `
  --resource-group $RG_NAME `
  --environment $ENV_NAME `
  --image "$ACR_NAME.azurecr.io/api:latest" `
  --target-port 8000 `
  --ingress external `
  --cors-allowed-origins "*" `
  --env-vars `
    AZURE_STORAGE_CONNECTION_STRING=$STORAGE_STR `
    AZURE_STORAGE_CONTAINER_NAME=prescriptions `
    AI_SERVICE_URL=$AI_URL `
    SECRET_KEY=supersecret `
    ALGORITHM=HS256 `
    ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 4. Get API URL
```powershell
$API_URL = "https://" + (az containerapp show --name api-app --resource-group $RG_NAME --query properties.configuration.ingress.fqdn -o tsv)
Write-Host "API URL: $API_URL"
```

---

## Phase 5: Update Frontend & Final Deploy

Your frontend currently points to `localhost`. We need to point it to the cloud API.

### 1. Update Code
1.  Open `frontend/app.js`.
2.  Change line 2 to use the **Cloud API URL** you just generated:
    ```javascript
    // const API_URL = 'http://localhost:8000';
    const API_URL = 'https://api-app......azurecontainerapps.io'; 
    ```
3.  Save the file.

### 2. Build & Push Frontend (Cloud Version)
```powershell
cd ../../frontend
docker build -t "$ACR_NAME.azurecr.io/frontend:latest" .
docker push "$ACR_NAME.azurecr.io/frontend:latest"
```

### 3. Deploy Frontend
```powershell
az containerapp create `
  --name frontend-app `
  --resource-group $RG_NAME `
  --environment $ENV_NAME `
  --image "$ACR_NAME.azurecr.io/frontend:latest" `
  --target-port 80 `
  --ingress external
```

### 4. Done!
Get your final website URL:
```powershell
az containerapp show --name frontend-app --resource-group $RG_NAME --query properties.configuration.ingress.fqdn
```

Open that link on your phone or laptop. You are live! 🚀

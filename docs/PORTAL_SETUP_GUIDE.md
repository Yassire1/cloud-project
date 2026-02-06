# Azure Portal Setup Guide - Manual Method

This guide walks you through creating all Azure infrastructure using **only the Azure Portal (website)**. Perfect for beginners who want to see and understand each resource.

## Prerequisites

- Active Azure account with **Azure for Students** ($200 credit) or similar subscription
- Logged in to [portal.azure.com](https://portal.azure.com)

---

## Step 1: Create Resource Group (The Master Folder)

1. In the Azure Portal, search for **"Resource groups"** in the top search bar
2. Click **+ Create**
3. Fill in:
   - **Subscription**: Your subscription name
   - **Resource group**: `ordonnance-rg`
   - **Region**: `West Europe` (or `East US`)
4. Click **Review + create** → **Create**

**What you did**: Created a container to hold all your project resources.

---

## Step 2: Create Storage Account (The File Cabinet)

1. Search for **"Storage accounts"** in the top search bar
2. Click **+ Create**
3. Fill in:
   - **Subscription**: Your subscription
   - **Resource group**: `ordonnance-rg` (select from dropdown)
   - **Storage account name**: `cloudprojectstrgXXXX` (replace XXXX with your name or numbers - must be globally unique!)
   - **Region**: Same as resource group
   - **Performance**: Standard
   - **Redundancy**: LRS (Locally Redundant Storage)
4. Click **Review + create** → **Create**
5. Wait for deployment (30 seconds)
6. Click **Go to resource**
7. On the left menu, click **Data storage → Containers**
8. Click **+ Container**
9. Name: `prescriptions`
10. **Public access level**: Private
11. Click **Create**

**Get your connection string**:
1. On the left menu, click **Security + networking → Access keys**
2. Click **Show** next to **Connection string** under **key1**
3. Copy the entire connection string
4. Save it in `services/api/.env` as `AZURE_STORAGE_CONNECTION_STRING="..."`

---

## Step 3: Create Azure OpenAI Resource (The Brain)

1. Search for **"Azure OpenAI"** in the top search bar
2. Click **+ Create**
3. Fill in:
   - **Subscription**: Your subscription
   - **Resource group**: `ordonnance-rg`
   - **Region**: `Sweden Central` or `East US 2` (regions with GPT-4o availability)
   - **Name**: `cloud-project-openai`
   - **Pricing tier**: Standard S0
4. Click **Review + create** → **Create**
5. Wait for deployment (1-2 minutes)
6. Click **Go to resource**

**Deploy the GPT-4o model**:
1. Click the **"Explore Foundry portal"** button (blue button in the center)
2. In the Foundry portal (dark interface), click **Deployments** in the left sidebar (under "Shared resources")
3. Click **+ Create new deployment**
4. Fill in:
   - **Select model**: `gpt-4o`
   - **Model version**: Latest (e.g., `2024-11-20`)
   - **Deployment name**: `gpt-4o` (CRITICAL: must be exactly this!)
   - **Deployment type**: Global Standard
5. Click **Create resource and deploy**

**Get your API keys**:
1. Go back to the Azure Portal tab (white interface)
2. On your Azure OpenAI resource, click **Resource Management → Keys and Endpoint**
3. Copy **Key 1**
4. Copy **Endpoint** (e.g., `https://cloud-project-openai.openai.azure.com/`)
5. Save both in `services/api/.env`:
   ```
   AZURE_OPENAI_API_KEY="your-key-here"
   AZURE_OPENAI_ENDPOINT="https://your-endpoint.openai.azure.com/"
   AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4o"
   ```

---

## Step 4: Create Container Registry (The Docker Hub)

1. Search for **"Container registries"** in the top search bar
2. Click **+ Create**
3. Fill in:
   - **Subscription**: Your subscription
   - **Resource group**: `ordonnance-rg`
   - **Registry name**: `cloudprojectacrXXXX` (replace XXXX - must be globally unique!)
   - **Location**: Same as resource group
   - **SKU**: Basic
4. Click **Review + create** → **Create**
5. Wait for deployment (30 seconds)
6. Click **Go to resource**
7. On the left menu, click **Settings → Access keys**
8. Toggle **Admin user** to **Enabled**
9. Copy:
   - **Login server** (e.g., `cloudprojectacrkhalid.azurecr.io`)
   - **Username**
   - **password** (either one)

**You will use these later to push Docker images from your terminal.**

---

## Step 5: Build and Push Docker Images (From Your Computer)

Now that Azure resources exist, we need to upload our code as Docker images.

### 5.1 Login to Azure Container Registry

Open **PowerShell** in your project folder:

```powershell
# Login to your registry
docker login cloudprojectacrXXXX.azurecr.io
# Username: (paste from Step 4)
# Password: (paste from Step 4)
```

### 5.2 Build and Push Images

```powershell
# Build API service
cd services/api
docker build -t cloudprojectacrXXXX.azurecr.io/api:latest .
docker push cloudprojectacrXXXX.azurecr.io/api:latest

# Build AI service
cd ../ai
docker build -t cloudprojectacrXXXX.azurecr.io/ai:latest .
docker push cloudprojectacrXXXX.azurecr.io/ai:latest

# Build Frontend
cd ../../frontend
docker build -t cloudprojectacrXXXX.azurecr.io/frontend:latest .
docker push cloudprojectacrXXXX.azurecr.io/frontend:latest
```

---

## Step 6: Create Container Apps (The Servers)

### 6.1 Create Container App Environment

1. Search for **"Container Apps"** in the top search bar
2. Click **+ Create**
3. **Basics** tab:
   - **Subscription**: Your subscription
   - **Resource group**: `ordonnance-rg`
   - **Container app name**: `api-app`
   - **Region**: Same as before
   - **Container Apps Environment**: Click **Create new**
     - **Environment name**: `ordonnance-env`
     - **Zone redundancy**: Disabled
     - Click **Create**

### 6.2 Configure API Container

4. **Container** tab:
   - **Name**: `api`
   - **Image source**: Azure Container Registry
   - **Registry**: Select your registry (`cloudprojectacrXXXX.azurecr.io`)
   - **Image**: `api`
   - **Image tag**: `latest`
   - **CPU and memory**: 0.5 CPU, 1 GB memory

5. **Ingress** tab:
   - **Ingress**: Enabled
   - **Ingress traffic**: Accepting traffic from anywhere
   - **Target port**: `8000`

6. **Environment variables**:
   - Add each variable from your `services/api/.env` file as a **Secret** (click "+ Add" and select "Secret" for sensitive values)

7. Click **Review + create** → **Create**

### 6.3 Create AI Service Container App

Repeat the above steps with these changes:
- **Container app name**: `ai-app`
- **Image**: `ai`
- **Target port**: `8001`
- **Environment variables**: Use `services/ai/.env` values

### 6.4 Create Frontend Container App

Repeat again with:
- **Container app name**: `frontend-app`
- **Image**: `frontend`
- **Target port**: `80`
- **Environment variables**: Update `API_URL` in `frontend/app.js` to point to your API app URL

---

## Step 7: Test Your Application

1. Go to **Container Apps** in the portal
2. Click on `frontend-app`
3. Find the **Application URL** (e.g., `https://frontend-app.xxx.azurecontainerapps.io`)
4. Open it in your browser
5. Login with:
   - Username: `patient`
   - Password: `demo123`
6. Upload a prescription image or PDF

---

## Troubleshooting

### "Deployment not found" in Foundry portal
- Refresh the page
- Check the **Deployments** section in the left sidebar (under "Shared resources")
- Verify the deployment name is exactly `gpt-4o`

### "Insufficient Quota" error
- Your deployment likely already exists (quota is 100% used by it)
- Refresh the portal to see it

### Container App doesn't start
- Check **Logs** in the Container App portal page
- Verify environment variables are set correctly
- Ensure Docker images pushed successfully

### Storage Access Denied
- Verify the connection string is correct (no extra spaces)
- Check the container name is `prescriptions`

---

## Cleanup (When Done)

To avoid charges:
1. Go to **Resource groups**
2. Click `ordonnance-rg`
3. Click **Delete resource group**
4. Type the resource group name to confirm
5. Click **Delete**

This deletes everything at once.

---

## Cost Estimate

With Azure for Students ($200 credit):
- **Storage**: ~$0.02/day
- **Container Apps**: ~$1/day (with minimal traffic)
- **OpenAI**: ~$0.10/demo (depends on usage)

**Total for 4-hour demo**: Less than $1

You are well within the free credit!

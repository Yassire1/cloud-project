# Azure Beginner's Guide - Cloud Computing Concepts

This guide explains cloud concepts in simple terms to help you understand what you're building.

## What is Cloud Computing?

Think of cloud computing like **renting an apartment** instead of building a house:
- You don't own the physical servers (building materials)
- You pay only for what you use (monthly rent)
- You can scale up/down easily (move to a bigger/smaller apartment)
- Someone else handles maintenance (the landlord handles repairs)

---

## Azure Core Concepts

### 1. Resource Group (The Master Folder)

**What it is**: A container that holds related Azure resources.

**Real-world analogy**: Like a physical folder where you keep all documents for one project.

**Why you need it**:
- Organizes all your project's resources in one place
- Makes it easy to delete everything at once when done
- Allows you to see total costs for the entire project

**Example**: Your `ordonnance-rg` resource group contains:
- Storage Account
- Container Apps
- Azure OpenAI Service
- Container Registry

---

### 2. Storage Account (The File Cabinet)

**What it is**: A place to store files (images, PDFs, videos, etc.) in the cloud.

**Real-world analogy**: Like Google Drive or Dropbox, but for your application.

**Components**:
- **Storage Account**: The entire filing cabinet
- **Container**: A drawer inside the cabinet (we call ours "prescriptions")
- **Blob**: An individual file inside the drawer

**Why you need it**:
- Stores uploaded prescription images/PDFs
- Accessible from anywhere via URLs
- Auto-deletes files after 1 hour (privacy!)

**Key concept - Connection String**: 
Think of it as the "key and address" to access your file cabinet. It looks like:
```
DefaultEndpointsProtocol=https;AccountName=mystorageacct;AccountKey=xxx;...
```

---

### 3. Azure OpenAI (The Brain)

**What it is**: A powerful AI service that can understand images and text, then generate human-like explanations.

**Real-world analogy**: Like having a medical expert who can read prescriptions and explain them in simple language.

**Components**:
- **Resource**: The "office" where the AI lives
- **Deployment**: The specific AI model you're using (gpt-4o)
- **Endpoint**: The "address" where your code talks to the AI
- **API Key**: The "password" to use the AI

**Why you need it**:
- Reads prescription images using Vision capabilities
- Extracts text from PDFs
- Generates simple explanations

**Key terms**:
- **GPT-4o**: The latest AI model from OpenAI (the "o" stands for "omni" - can handle text + images)
- **Tokens**: How AI usage is measured (roughly 1 token = 4 characters)
- **Deployment Name**: The nickname you give your model (`gpt-4o`)

---

### 4. Container Registry (The Docker Hub)

**What it is**: A private storage place for your application's Docker images.

**Real-world analogy**: Like a private photo album on Google Photos, but for code packages.

**Why you need it**:
- Stores your application code as "images"
- Azure Container Apps pull images from here to run your app
- Keeps your code private and secure

**Key concept - Docker Image**:
Think of it as a "snapshot" of your application with all its dependencies frozen in time. Like a ZIP file that contains your code + Python + all libraries, ready to run anywhere.

---

### 5. Container Apps (The Servers)

**What it is**: The actual computers (servers) that run your application code.

**Real-world analogy**: Like renting a laptop that's always on, running your application 24/7.

**Why you need it**:
- Runs your API, AI service, and frontend
- Auto-scales (adds more "laptops") if traffic increases
- Auto-restarts if something crashes

**Components**:
- **Environment**: The "datacenter" where your apps live
- **Container App**: One specific application (api-app, ai-app, frontend-app)
- **Ingress**: The "door" that allows internet traffic to reach your app
- **Target Port**: The specific "room number" inside the app (8000, 8001, 80)

**Key concept - Environment Variables**:
Think of them as "settings" or "configuration" that your code reads. Like telling your app:
- "Here's the password to the storage account"
- "Here's the AI's address"
- "Here's the secret key for user logins"

---

## Cloud Architecture Patterns

### Microservices Architecture (What You're Building)

**What it is**: Breaking your application into small, independent pieces that talk to each other.

**Your project structure**:
```
┌──────────────┐
│   Frontend   │  (User Interface - HTML/JS)
│  Container   │
└──────┬───────┘
       │
       ↓ (HTTP requests)
┌──────────────┐
│   API        │  (Orchestrator - handles uploads, auth)
│  Container   │
└──────┬───────┘
       │
       ├→ Azure Storage (saves files)
       │
       ↓ (HTTP requests)
┌──────────────┐
│   AI         │  (Processor - extracts and explains)
│  Container   │
└──────┬───────┘
       │
       ↓ (API calls)
┌──────────────┐
│ Azure OpenAI │  (Brain - GPT-4o model)
└──────────────┘
```

**Benefits**:
- Each piece can be updated independently
- Easier to debug (know exactly where the problem is)
- Can scale specific parts (e.g., add more AI containers if needed)

---

## Common Azure Terms

| Term | Simple Explanation |
|------|-------------------|
| **Subscription** | Your "account" - tied to billing |
| **Region** | Physical datacenter location (e.g., "West Europe") |
| **SKU** | Pricing tier (Basic, Standard, Premium) |
| **Redundancy** | How many backup copies of your data (LRS = 3 copies in one datacenter) |
| **Ingress** | Incoming traffic (requests from the internet to your app) |
| **Egress** | Outgoing traffic (your app's responses) |
| **SAS Token** | Temporary password to access a specific file |
| **CORS** | Security rule allowing websites to talk to your API |

---

## Security Concepts

### Authentication vs Authorization

**Authentication**: Proving who you are (login with username/password)
**Authorization**: Checking what you're allowed to do (can you delete files?)

**Your project**:
1. User logs in (authentication)
2. Gets a JWT token (a "temporary badge")
3. Sends the badge with every request
4. API checks the badge (authorization) before allowing actions

### Environment Variables vs Secrets

**Environment Variable**: Configuration setting
**Secret**: Sensitive environment variable (passwords, keys)

**Why care?**:
- Never put secrets in your code files!
- Always use `.env` files (not committed to Git)
- In production, use Azure Key Vault (secure vault for secrets)

---

## Pricing and Free Tier

### Azure for Students

- **Free credit**: $200
- **Duration**: 12 months
- **No credit card required** (for students with .edu email)

### What your project costs:

| Service | Cost/day | Monthly | Notes |
|---------|----------|---------|-------|
| Storage Account | $0.02 | $0.60 | Depends on file count |
| Container Apps | $1.00 | $30.00 | With minimal traffic |
| Azure OpenAI | Variable | ~$5-10 | Pay-per-token |
| Container Registry | $0.17 | $5.00 | Basic tier |

**For a 4-hour demo**: Less than $1 total

---

## Troubleshooting Tips

### "Resource already exists"
- Names must be globally unique (millions of Azure users!)
- Add your name or random numbers (e.g., `storage123khalid`)

### "Access Denied"
- Check if you copied the full connection string
- Verify no extra spaces at the start/end

### "Deployment failed"
- Read the error message carefully
- Check the "Notifications" bell icon (top-right in portal)
- Look at "Activity Log" in the resource group

### "Out of quota"
- Some free subscriptions have limits (e.g., 4 container apps max)
- Delete old test resources to free up quota

---

## Next Steps

1. ✅ Understand concepts (you're here!)
2. 📋 Follow the [Portal Setup Guide](PORTAL_SETUP_GUIDE.md) step-by-step
3. 🐳 Build and push Docker images
4. 🚀 Deploy Container Apps
5. 🧪 Test your application

**Remember**: Cloud computing is like LEGO blocks - you're assembling pre-built pieces (Storage, AI, Containers) to build something useful!

Good luck with your project!

# Demo Script - Medical Ordonnance Explainer

**Duration**: 15-20 minutes  
**Audience**: Technical evaluators, stakeholders  
**Goal**: Demonstrate cloud architecture, AI integration, and working application

---

## Pre-Demo Checklist

- [ ] Application deployed and tested
- [ ] Test prescriptions prepared (PDF + Image)
- [ ] Browser tabs pre-opened
- [ ] Azure Portal logged in
- [ ] Presentation slides ready (optional)
- [ ] Backup plan if live demo fails

---

## Demo Structure

### 1. Introduction (2 minutes)

**Script**:
> "Today I'm presenting the Medical Ordonnance Explainer - a cloud-native application that helps patients understand their prescriptions using AI.
>
> The problem: Medical prescriptions contain complex terminology that patients struggle to understand.
>
> Our solution: Upload a prescription image or PDF, and receive a simple explanation powered by Azure OpenAI's GPT-4o Vision model."

**Show**: Title slide with project name and architecture diagram

---

### 2. Architecture Overview (3 minutes)

**Script**:
> "This is a microservices application deployed entirely on Azure using Platform-as-a-Service components. Let me walk you through the architecture:
>
> - **Frontend**: HTML/CSS/JavaScript served from Azure Container Apps
> - **API Service**: FastAPI orchestrator handling authentication and file uploads
> - **AI Service**: FastAPI worker for text extraction and AI processing
> - **Storage**: Azure Blob Storage with 1-hour auto-delete for privacy
> - **AI**: Azure OpenAI GPT-4o with Vision capabilities
>
> The key design principles:
> 1. **Separation of concerns** - Each service has a single responsibility
> 2. **Scalability** - Container Apps auto-scale based on demand
> 3. **Security** - JWT authentication and private storage
> 4. **Privacy** - Files auto-delete after 1 hour"

**Show**: Architecture diagram from PROJECT_SUMMARY.md

---

### 3. Azure Resources (3 minutes)

**Navigate to Azure Portal**:

1. **Resource Group**:
   > "Everything is organized in a single resource group for easy management."
   
   Show: `ordonnance-rg` with all resources listed

2. **Storage Account**:
   > "This is where uploaded files are stored temporarily."
   
   Show: Container `prescriptions` (empty or with test files)

3. **Azure OpenAI**:
   > "Our AI brain - GPT-4o deployed here."
   
   Show: Deployment list with `gpt-4o`

4. **Container Apps**:
   > "Three microservices running as containers."
   
   Show: `api-app`, `ai-app`, `frontend-app` with their URLs

---

### 4. Live Application Demo (5 minutes)

**Open the Frontend URL**

#### Step 1: Login
> "The application has simple authentication to ensure only authorized users can upload sensitive medical documents."

- Username: `patient`
- Password: `demo123`
- **Point out**: JWT token authentication in the console (optional)

#### Step 2: Upload a PDF Prescription
> "Let's upload a prescription PDF. The system will extract the text and explain it."

- Drag and drop the PDF
- **Narrate while loading**:
  > "Right now:
  > 1. File is being uploaded to Azure Blob Storage
  > 2. API service generates a secure SAS URL
  > 3. AI service extracts text using PyPDF
  > 4. Text is sent to Azure OpenAI
  > 5. GPT-4o generates a simple explanation"

- **Show result**:
  > "Here we see:
  > - **Extracted Text**: Raw content from the PDF
  > - **Explanation**: Patient-friendly explanation with:
  >   - Medication names
  >   - Purpose of each medication
  >   - Dosage instructions
  >   - Important warnings"

#### Step 3: Upload an Image Prescription
> "Now let's try an image - a scanned or photographed prescription."

- Upload JPG/PNG
- **Narrate**:
  > "For images, we use GPT-4o's Vision capability. It can read handwriting, understand layouts, and extract medical information directly from the image."

- **Show result**

#### Step 4: Error Handling (Optional)
> "Let me show you the error handling."

- Try uploading a .txt file
- **Point out**: Clear error message "File type not supported"

---

### 5. Technical Deep Dive (Optional - 3 minutes)

**If audience is technical, show code**:

#### Backend Code
Open `services/api/main.py` in VS Code:

> "Here's the upload endpoint. Notice:
> - FastAPI for modern Python async
> - JWT dependency injection for auth
> - Integration with Azure SDK
> - Error handling with try-except"

#### AI Service
Open `services/ai/llm_client.py`:

> "This is where we interact with Azure OpenAI:
> - System prompt engineering for medical context
> - Vision API for image processing
> - Structured response format"

#### Frontend
Open `frontend/app.js`:

> "Simple vanilla JavaScript:
> - No frameworks needed for this scope
> - Drag-and-drop file upload
> - Token-based authentication
> - Clean error handling"

---

### 6. DevOps & CI/CD (2 minutes)

**Show** (optional):

1. **Docker Compose**:
   > "For local development, everything runs with one command: `docker-compose up`"

2. **GitHub Actions** (if set up):
   > "Continuous deployment pipeline:
   > - Build Docker images
   > - Push to Azure Container Registry
   > - Deploy to Container Apps
   > - Health checks"

3. **Monitoring**:
   > "We can monitor the application through Container Apps logs and Application Insights (if configured)."

---

### 7. Security & Privacy (2 minutes)

**Highlight**:

1. **Authentication**:
   > "JWT tokens with 1-hour expiration"

2. **Data Privacy**:
   > "Uploaded files are automatically deleted after 1 hour. No long-term storage of sensitive medical data."
   
   Show: Blob Storage with timestamp metadata (if files exist)

3. **Network Security**:
   > "All communication over HTTPS. Storage container is private - no public access."

4. **Secrets Management**:
   > "In production, secrets would be stored in Azure Key Vault, not environment variables."

---

### 8. Scalability & Cost (1 minute)

**Explain**:

> "This architecture scales automatically:
> - Container Apps scale from 0 to 10 replicas based on demand
> - Storage is virtually unlimited
> - OpenAI scales automatically
>
> Cost for this demo setup: Less than $1 for a 4-hour session with Azure for Students credits."

---

### 9. Q&A (3-5 minutes)

**Common Questions**:

**Q: Why microservices instead of monolith?**
> "Separation of concerns - the AI processing is isolated from the API logic. We can scale them independently and swap out the AI service without touching the API."

**Q: Why not use Azure Cognitive Services OCR?**
> "GPT-4o Vision provides both OCR and understanding in one step. It can interpret context, not just extract text."

**Q: What about GDPR compliance?**
> "The 1-hour auto-delete ensures minimal data retention. For production, we'd add user consent, data processing agreements, and audit logs."

**Q: How do you handle scalability?**
> "Container Apps auto-scale based on HTTP requests. For extreme scale, we'd add a queue (Azure Service Bus) between services."

**Q: What if the AI service fails?**
> "Retry logic in the API service. For production, we'd add circuit breakers and fallback responses."

---

## Backup Demo Plan

**If live demo fails:**

1. **Have screenshots/video** ready
2. **Show logs** to explain what went wrong
3. **Demonstrate locally** with Docker Compose
4. **Walk through code** instead of live app

---

## Post-Demo Talking Points

### Achievements
- ✅ Full microservices architecture
- ✅ Cloud-native (Azure PaaS)
- ✅ AI integration (GPT-4o Vision)
- ✅ Security (JWT, auto-delete)
- ✅ Scalability (Container Apps)
- ✅ DevOps-ready (Docker, CI/CD)

### Lessons Learned
- Azure Portal can be slow for new resources
- GPT-4o Vision is powerful but not 100% accurate with handwriting
- Microservices add complexity but improve maintainability
- Cloud costs can add up - monitoring is essential

### Future Enhancements
- User accounts with prescription history
- Multi-language support
- Mobile app
- Integration with pharmacy databases
- Drug interaction warnings

---

## Presentation Tips

1. **Practice timing** - Stick to 15-20 minutes
2. **Have backup** - Screenshots, local demo
3. **Know your audience** - Adjust technical depth
4. **Be honest** - Acknowledge limitations
5. **Show enthusiasm** - This is cool tech!
6. **Test everything** - Run through the demo 2-3 times before

---

## Demo Checklist (30 min before)

- [ ] Application is running
- [ ] Test upload works
- [ ] Azure Portal logged in
- [ ] VS Code open with code
- [ ] Browser cache cleared
- [ ] Test prescriptions ready
- [ ] Backup screenshots/video ready
- [ ] Laptop charged
- [ ] Internet connection stable
- [ ] Screen sharing tested (if virtual)

---

**Good luck with your demo! 🚀**

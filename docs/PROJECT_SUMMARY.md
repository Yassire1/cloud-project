# Project Summary - Medical Ordonnance Explainer

## Executive Summary

A cloud-native microservices application that helps patients understand their medical prescriptions by uploading images or PDFs and receiving simple, AI-generated explanations.

## Business Problem

**Challenge**: Medical prescriptions contain complex terminology that patients struggle to understand, leading to:
- Medication errors
- Non-compliance with treatment
- Unnecessary doctor visits for clarification

**Solution**: An AI-powered web application that:
- Accepts prescription uploads (PDF/Images)
- Extracts medical information
- Provides simple, patient-friendly explanations
- Ensures privacy with auto-delete (1-hour retention)

## Technical Architecture

### High-Level Design

```
┌─────────────┐
│   Patient   │
└──────┬──────┘
       │ (Browser)
       ↓
┌─────────────────┐
│   Frontend      │ (HTML/CSS/JS on Azure Static Web Apps)
│   Port: 3000    │
└──────┬──────────┘
       │ (HTTPS)
       ↓
┌─────────────────┐
│   API Service   │ (FastAPI on Azure Container Apps)
│   Port: 8000    │ • Authentication (JWT)
│                 │ • File upload orchestration
│                 │ • Azure Blob Storage integration
└──────┬──────────┘
       │ (HTTP)
       ├─→ Azure Blob Storage (File storage with 1-hour TTL)
       │
       ↓
┌─────────────────┐
│   AI Service    │ (FastAPI on Azure Container Apps)
│   Port: 8001    │ • PDF text extraction (PyPDF)
│                 │ • Image processing (PyMuPDF)
│                 │ • LLM integration
└──────┬──────────┘
       │ (HTTPS)
       ↓
┌─────────────────┐
│  Azure OpenAI   │ GPT-4o with Vision
│  (GPT-4o)       │ • Text understanding
│                 │ • Image analysis
│                 │ • Explanation generation
└─────────────────┘
```

### Microservices Breakdown

#### 1. Frontend Service
- **Technology**: Vanilla JavaScript, HTML5, CSS3
- **Hosting**: Azure Static Web Apps (or Nginx container)
- **Responsibilities**:
  - User authentication UI
  - File upload interface
  - Result display
- **Key Features**:
  - Drag-and-drop upload
  - Responsive design
  - Token-based authentication

#### 2. API Service (Orchestrator)
- **Technology**: Python 3.11, FastAPI
- **Hosting**: Azure Container Apps
- **Responsibilities**:
  - User authentication (JWT)
  - File upload validation
  - Azure Blob Storage integration
  - Request routing to AI service
- **Endpoints**:
  - `POST /token` - User login
  - `POST /upload` - File upload
  - `GET /health` - Health check

#### 3. AI Service (Processor)
- **Technology**: Python 3.11, FastAPI
- **Hosting**: Azure Container Apps
- **Responsibilities**:
  - PDF text extraction
  - Image preprocessing
  - LLM prompt engineering
  - Response formatting
- **Libraries**:
  - `pypdf` - PDF text extraction
  - `pymupdf` - PDF to image conversion
  - `openai` - Azure OpenAI SDK
- **Endpoints**:
  - `POST /extract-and-explain` - Main processing
  - `GET /health` - Health check

### Data Flow

1. **Upload Flow**:
   ```
   User → Frontend → API Service → Azure Blob Storage
                                 ↓
                          Generate SAS URL (2-hour expiry)
                                 ↓
                          AI Service ← URL
                                 ↓
                          Azure OpenAI
                                 ↓
                          Response → API → Frontend → User
   ```

2. **Cleanup Flow**:
   ```
   Scheduled Job (every 30 min)
         ↓
   Query Blob Storage for files > 1 hour old
         ↓
   Delete expired blobs
   ```

## Azure Services Used

| Service | Purpose | Configuration |
|---------|---------|---------------|
| **Resource Group** | Logical container | `ordonnance-rg` |
| **Container Apps** | Microservices hosting | 3 apps (API, AI, Frontend) |
| **Container Registry** | Docker image storage | `cloudprojectacr` |
| **Blob Storage** | File storage | LRS, Private container |
| **Azure OpenAI** | AI processing | GPT-4o deployment |
| **Application Insights** | Monitoring (optional) | Telemetry |

## Security Implementation

### Authentication
- **Method**: OAuth2 with JWT tokens
- **Flow**: Username/password → JWT token → Bearer authentication
- **Expiration**: 60 minutes
- **Algorithm**: HS256

### Authorization
- **Pattern**: Token-based access control
- **Protected endpoints**: `/upload`, `/me`
- **Public endpoints**: `/token`, `/health`

### Data Privacy
- **Upload**: Encrypted in transit (HTTPS)
- **Storage**: Private container (no public access)
- **SAS Tokens**: 2-hour expiry for processing
- **Retention**: Auto-delete after 1 hour
- **Compliance**: GDPR-ready (configurable retention)

### Secrets Management
- **Local**: `.env` files (gitignored)
- **Production**: Azure Key Vault (recommended)
- **Environment variables**: Injected at runtime

## Scalability & Reliability

### Horizontal Scaling
- **Container Apps**: Auto-scale based on HTTP requests
- **Configuration**: Min 1, Max 10 replicas per service

### Resilience
- **Health checks**: `/health` endpoints on all services
- **Retries**: HTTP client retry logic
- **Timeouts**: 60-second timeout for AI processing

### Performance Optimization
- **Async processing**: FastAPI async endpoints
- **Connection pooling**: HTTP client reuse
- **Caching**: Static assets cached by Nginx

## Cost Optimization

### Development
- **Local**: Docker Compose (free)
- **Azure**: Free tier eligibility

### Production Estimate (per month)
| Component | Cost |
|-----------|------|
| Container Apps (3 × 0.5 vCPU) | ~$30 |
| Storage Account (100GB, 1000 ops) | ~$2 |
| Container Registry (Basic) | ~$5 |
| Azure OpenAI (1M tokens) | ~$10-20 |
| **Total** | **~$50/month** |

**Azure for Students**: $200 credit covers 4 months

## Deployment Pipeline

### CI/CD (GitHub Actions)

```yaml
1. Code Push → GitHub
2. Build Docker images
3. Push to Azure Container Registry
4. Deploy to Container Apps
5. Run health checks
6. Notify team
```

### Environments
- **Development**: Local Docker Compose
- **Staging**: Azure Container Apps (staging slot)
- **Production**: Azure Container Apps (production slot)

## Monitoring & Observability

### Metrics
- Request count
- Response time (p50, p95, p99)
- Error rate
- Token usage (OpenAI)

### Logging
- **Format**: JSON structured logs
- **Destination**: Container Apps logs → Application Insights
- **Retention**: 30 days

### Alerts
- API response time > 5s
- Error rate > 5%
- Storage quota > 80%

## Testing Strategy

### Unit Tests
- API endpoint logic
- Authentication functions
- Storage client methods

### Integration Tests
- End-to-end upload flow
- AI service communication
- Azure Storage operations

### Manual Testing
- Browser compatibility
- File format validation
- Error handling

## Known Limitations

1. **File Size**: 10MB limit (frontend validation)
2. **Concurrent Users**: ~50 simultaneous (container scaling needed for more)
3. **Language Support**: English only (model limitation)
4. **Medical Disclaimer**: Educational tool, not medical advice
5. **Vision Limitations**: Handwriting may be challenging for GPT-4o

## Future Enhancements

### Phase 2 (Post-MVP)
- [ ] Multi-language support
- [ ] User accounts with history
- [ ] Medication database integration
- [ ] Mobile app (React Native)
- [ ] Voice explanation (text-to-speech)

### Phase 3 (Advanced)
- [ ] Prescription validity checking
- [ ] Drug interaction warnings
- [ ] Pharmacy locator
- [ ] Doctor messaging

## Success Metrics

### User Metrics
- Upload success rate > 95%
- Average explanation time < 10s
- User satisfaction score > 4/5

### Technical Metrics
- API uptime > 99.9%
- Average response time < 2s
- Zero data breaches

### Business Metrics
- Reduce doctor clarification visits by 30%
- Improve medication compliance by 20%

## Team & Roles

- **Project Lead**: Architecture & deployment
- **Backend Developer**: API & AI services
- **Frontend Developer**: UI/UX
- **DevOps Engineer**: CI/CD & monitoring

## Timeline

- **Week 1**: Local development & testing
- **Week 2**: Azure infrastructure setup
- **Week 3**: Deployment & integration
- **Week 4**: Testing & documentation
- **Demo**: 4-hour presentation

## Documentation

- [README](../README.md) - Project overview
- [Quick Start](quickstart.md) - Local setup
- [Azure Prerequisites](PREREQUISITES.md) - Requirements
- [Portal Setup Guide](PORTAL_SETUP_GUIDE.md) - Manual deployment
- [Testing Guide](TESTING.md) - Test procedures
- [Demo Script](demo-script.md) - Presentation guide

## Repository Structure

```
cloud_project/
├── .github/
│   └── workflows/         # CI/CD pipelines
├── services/
│   ├── api/              # API orchestrator
│   │   ├── main.py
│   │   ├── auth.py
│   │   ├── storage.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── ai/               # AI processor
│       ├── main.py
│       ├── extraction.py
│       ├── llm_client.py
│       ├── Dockerfile
│       └── requirements.txt
├── frontend/             # Web UI
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                 # Documentation
├── infra/               # Azure templates (optional)
├── docker-compose.yml   # Local development
└── README.md
```

## Conclusion

This project demonstrates:
- ✅ **Cloud-native architecture** (Azure PaaS services)
- ✅ **Microservices design** (separation of concerns)
- ✅ **Modern DevOps** (containers, CI/CD)
- ✅ **AI integration** (Azure OpenAI, GPT-4o Vision)
- ✅ **Security best practices** (JWT, secrets management)
- ✅ **Data privacy** (auto-deletion, GDPR-ready)

**Production-ready**: With minor adjustments (Key Vault, custom domain, WAF), this can serve real users.

---

**Contact**: [Your Team]  
**Last Updated**: February 2026

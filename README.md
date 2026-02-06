# Medical Ordonnance Explainer

A cloud-based microservices application that helps patients understand their medical prescriptions by uploading prescription images or PDFs.

## Architecture

- **Frontend**: Simple HTML/CSS/JS interface
- **API Service**: FastAPI orchestrator for file uploads, authentication, and coordination
- **AI Service**: FastAPI service for document extraction and LLM-based explanation
- **Storage**: Azure Blob Storage (1-hour retention)
- **AI**: Azure OpenAI (GPT-4o with Vision)

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Azure account with:
  - Azure Storage Account
  - Azure OpenAI Service
  - Azure Container Registry (for deployment)

### Local Development

1. **Clone and configure**:
```bash
cd cloud_project

# Copy environment templates
cp services/api/.env.example services/api/.env
cp services/ai/.env.example services/ai/.env

# Edit .env files with your Azure credentials
```

2. **Run with Docker**:
```bash
docker-compose up --build
```

3. **Access the application**:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- AI Service: http://localhost:8001

### Default Login
- Username: `patient`
- Password: `demo123`

## Project Structure

```
cloud_project/
├── services/
│   ├── api/          # Main API Gateway
│   └── ai/           # AI Processing Service
├── frontend/         # Web UI
├── infra/           # Azure deployment configs
└── docs/            # Documentation
```

## Documentation

- [Quick Start Guide](docs/quickstart.md)
- [Azure Prerequisites](docs/PREREQUISITES.md)
- [Deployment Guide](docs/deployment.md)
- [Testing Guide](docs/TESTING.md)
- [Demo Script](docs/demo-script.md)

## Features

- ✅ Upload medical prescriptions (PDF/Images)
- ✅ Automatic text extraction
- ✅ AI-powered explanation in simple language
- ✅ Secure authentication
- ✅ Auto-cleanup (1-hour retention)
- ✅ Microservices architecture
- ✅ Containerized deployment

## Technology Stack

- **Backend**: Python 3.11, FastAPI
- **Frontend**: HTML5, CSS3, Vanilla JS
- **AI**: Azure OpenAI (GPT-4o), PyPDF, PyMuPDF
- **Infrastructure**: Docker, Azure Container Apps
- **Storage**: Azure Blob Storage
- **CI/CD**: GitHub Actions

## License

Educational project for cloud computing demonstration.

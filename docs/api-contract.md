# API Contract

## Authentication

### POST /auth/login

**Request**:
```json
{
  "username": "string",
  "password": "string"
}
```

**Response** (200):
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in_seconds": 3600
}
```

## Documents

### POST /documents

Upload a new document for processing.

**Headers**:
- `Authorization: Bearer <token>`

**Request**: multipart/form-data
- `file`: PDF or image file (max 10MB)

**Response** (201):
```json
{
  "document_id": "uuid",
  "status": "queued",
  "expires_at": "ISO 8601 timestamp"
}
```

### GET /documents/{document_id}

Retrieve document processing status and results.

**Headers**:
- `Authorization: Bearer <token>`

**Response** (200):
```json
{
  "document_id": "uuid",
  "status": "done",
  "expires_at": "ISO 8601 timestamp",
  "structured_data": {
    "document_type": "ordonnance",
    "date": "2026-02-06",
    "prescriber": "Dr. Smith",
    "medications": [
      {
        "name": "Medication Name",
        "form": "tablet",
        "dose": "500mg",
        "frequency": "twice daily",
        "duration": "7 days",
        "instructions": "Take with food",
        "confidence": 0.95,
        "uncertainty_flags": []
      }
    ]
  },
  "plain_explanation": "This ordonnance prescribes...",
  "warnings": [],
  "disclaimer": "This information is for educational purposes only..."
}
```

**Status Values**:
- `queued`: Document received, awaiting processing
- `processing`: Currently being analyzed
- `done`: Processing complete
- `failed`: Processing error
- `expired`: Document retention period elapsed

## Health Check

### GET /health

**Response** (200):
```json
{
  "status": "healthy",
  "service": "api"
}
```

## AI Service (Internal)

### POST /extract

Internal endpoint called by API service.

**Request**:
```json
{
  "file_url": "string (SAS URL or blob path)",
  "file_type": "pdf|image"
}
```

**Response** (200):
```json
{
  "structured_data": { ... },
  "plain_explanation": "string",
  "warnings": ["string"]
}
```

# Testing Guide

## Local Testing

### 1. Environment Setup

Ensure `.env` files are configured:

```bash
# Copy templates
cp services/api/.env.example services/api/.env
cp services/ai/.env.example services/ai/.env

# Edit with your Azure credentials
```

### 2. Start Services

```bash
docker-compose up --build
```

Wait for all services to start:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- AI Service: http://localhost:8001

### 3. API Health Checks

```powershell
# Test API
curl http://localhost:8000/health

# Test AI Service
curl http://localhost:8001/health
```

### 4. Authentication Test

```powershell
# Login
$body = @{
    username = "patient"
    password = "demo123"
}
$response = Invoke-RestMethod -Uri "http://localhost:8000/token" -Method Post -ContentType "application/x-www-form-urlencoded" -Body $body

# Extract token
$token = $response.access_token
echo $token
```

### 5. File Upload Test

```powershell
# Prepare file
$filePath = "C:\path\to\test\prescription.pdf"

# Upload
$headers = @{
    Authorization = "Bearer $token"
}

$multipartContent = [System.Net.Http.MultipartFormDataContent]::new()
$fileStream = [System.IO.File]::OpenRead($filePath)
$fileContent = [System.Net.Http.StreamContent]::new($fileStream)
$multipartContent.Add($fileContent, "file", "prescription.pdf")

Invoke-RestMethod -Uri "http://localhost:8000/upload" -Method Post -Headers $headers -Body $multipartContent
```

### 6. Frontend Testing

1. Open http://localhost:3000
2. Login with `patient` / `demo123`
3. Upload a prescription image or PDF
4. Verify:
   - Loading indicator appears
   - Explanation is displayed
   - Extracted text is shown

---

## Manual Test Cases

### Test Case 1: PDF with Text Layer
**Input**: Standard prescription PDF with embedded text
**Expected**: Text extracted directly, explained by LLM

### Test Case 2: Scanned PDF (Image)
**Input**: Scanned prescription as PDF
**Expected**: Converted to image, processed by Vision

### Test Case 3: Image Upload
**Input**: JPG/PNG of prescription
**Expected**: Processed by GPT-4o Vision directly

### Test Case 4: Invalid File Type
**Input**: .txt or .docx file
**Expected**: Error message "File type not supported"

### Test Case 5: Large File
**Input**: 15MB image
**Expected**: Error message "File size must be less than 10MB"

### Test Case 6: Unauthorized Access
**Action**: Upload without token
**Expected**: 401 Unauthorized

### Test Case 7: Auto-Cleanup
**Action**: Wait 1 hour after upload
**Expected**: File deleted from blob storage

---

## Azure Deployment Testing

### 1. Container Registry Verification

```powershell
# Login to Azure
az login

# List images in registry
az acr repository list --name cloudprojectacrXXXX
```

Expected output:
```
[
  "api",
  "ai",
  "frontend"
]
```

### 2. Container Apps Health Check

```powershell
# Get API app URL
az containerapp show --name api-app --resource-group ordonnance-rg --query properties.configuration.ingress.fqdn -o tsv

# Test health endpoint
curl https://<api-app-url>/health
```

### 3. End-to-End Production Test

1. Get frontend URL from Azure Portal
2. Open in browser
3. Login
4. Upload prescription
5. Verify explanation

---

## Performance Testing

### Load Test (Optional)

```powershell
# Install Apache Bench (if needed)
choco install apache-httpd

# Test API endpoint
ab -n 100 -c 10 -H "Authorization: Bearer $token" http://localhost:8000/health
```

Expected:
- 100 requests
- 10 concurrent
- < 500ms average response time

---

## Debugging

### View API Logs

```bash
docker-compose logs api
```

### View AI Service Logs

```bash
docker-compose logs ai
```

### View Container App Logs (Azure)

1. Go to Container Apps in portal
2. Select `api-app`
3. Click **Monitoring → Log stream**

---

## Common Issues

### Issue: "Azure OpenAI authentication failed"
**Solution**: Verify `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_ENDPOINT` in `.env`

### Issue: "Storage connection failed"
**Solution**: Verify `AZURE_STORAGE_CONNECTION_STRING`

### Issue: Frontend can't reach API
**Solution**: Check `API_URL` in `frontend/app.js` matches your API URL

### Issue: CORS errors
**Solution**: Verify CORS middleware is enabled in both services

---

## Security Testing

### Test 1: Token Expiration
1. Login and get token
2. Wait 61 minutes
3. Try to upload
4. **Expected**: 401 Unauthorized

### Test 2: Invalid Token
1. Use fake token
2. Try to upload
3. **Expected**: 401 Unauthorized

### Test 3: SQL Injection Attempt
1. Try username: `admin' OR '1'='1`
2. **Expected**: Login fails (no SQL database, safe)

---

## Test Data

Sample prescriptions for testing:
- [Create simple text prescription PDF]
- [Use online prescription generator]
- [Take photo of sample prescription]

**Important**: Never use real patient data!

---

## Success Criteria

✅ All services start without errors
✅ Health endpoints return 200 OK
✅ Authentication works
✅ File upload succeeds
✅ Explanation is generated
✅ Files auto-delete after 1 hour
✅ No security vulnerabilities
✅ Frontend is responsive
✅ Error messages are clear

---

## Cleanup After Testing

```bash
# Stop containers
docker-compose down

# Remove volumes
docker-compose down -v

# Clean Docker
docker system prune -a
```

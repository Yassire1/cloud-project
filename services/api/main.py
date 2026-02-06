from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
import httpx
import os
from dotenv import load_dotenv

from schemas import Token, User, UploadResponse
from auth import authenticate_user, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from storage import upload_file_to_blob

load_dotenv()

app = FastAPI(title="Medical Ordonnance API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8001")

@app.get("/")
def read_root():
    return {"service": "Medical Ordonnance API", "status": "healthy"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/upload", response_model=UploadResponse)
async def upload_prescription(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a prescription file (PDF or image), extract text, and get explanation.
    """
    try:
        # Validate file type
        allowed_types = ["application/pdf", "image/jpeg", "image/png", "image/jpg"]
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed: PDF, JPG, PNG"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Upload to Azure Blob Storage
        file_url = upload_file_to_blob(
            file_content=file_content,
            file_name=file.filename,
            content_type=file.content_type
        )
        
        # Determine file type
        file_type = "pdf" if file.content_type == "application/pdf" else "image"
        
        # Call AI service for extraction and explanation
        async with httpx.AsyncClient(timeout=60.0) as client:
            ai_response = await client.post(
                f"{AI_SERVICE_URL}/extract-and-explain",
                json={
                    "file_url": file_url,
                    "file_type": file_type
                }
            )
            ai_response.raise_for_status()
            ai_data = ai_response.json()
        
        if not ai_data.get("success"):
            raise HTTPException(
                status_code=500,
                detail=f"AI processing failed: {ai_data.get('error')}"
            )
        
        return UploadResponse(
            file_url=file_url,
            extracted_text=ai_data["extracted_text"],
            explanation=ai_data["explanation"],
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
        )

@app.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Get current user information.
    """
    return current_user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

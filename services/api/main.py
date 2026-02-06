from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import os
from dotenv import load_dotenv

from schemas import UploadResponse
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

@app.post("/upload", response_model=UploadResponse)
async def upload_prescription(
    file: UploadFile = File(...)
):
    """
    Upload a prescription file (PDF or image), extract text, and get explanation.
    No authentication required - public endpoint.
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

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    Ask a text-based medical question without uploading a file.
    """
    try:
        # Call AI service with just text
        async with httpx.AsyncClient(timeout=60.0) as client:
            ai_response = await client.post(
                f"{AI_SERVICE_URL}/ask",
                json={"question": request.question}
            )
            ai_response.raise_for_status()
            ai_data = ai_response.json()
        
        return {
            "answer": ai_data.get("answer", "Sorry, I couldn't process your question."),
            "success": True
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process question: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

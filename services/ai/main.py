from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from schemas import ExtractionRequest, ExtractionResponse
from extraction import extract_text_from_pdf, get_image_url
from llm_client import explain_prescription_text, explain_prescription_image, answer_medical_question

load_dotenv()

app = FastAPI(title="AI Extraction Service")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"service": "AI Extraction Service", "status": "healthy"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/extract-and-explain", response_model=ExtractionResponse)
async def extract_and_explain(request: ExtractionRequest):
    """
    Extract text from a document (PDF or image) and generate an explanation.
    """
    try:
        extracted_text = ""
        explanation = ""
        
        if request.file_type == "pdf":
            # Extract text from PDF
            extracted_text = extract_text_from_pdf(request.file_url)
            
            # If we have text, use text-based explanation
            if extracted_text.strip() and "rendered as image" not in extracted_text:
                explanation = explain_prescription_text(extracted_text)
            else:
                # PDF has no extractable text, use vision
                explanation = explain_prescription_image(request.file_url)
                extracted_text = "PDF processed using vision (no text layer detected)"
        
        elif request.file_type in ["image", "jpg", "jpeg", "png"]:
            # For images, use vision directly
            image_url = get_image_url(request.file_url)
            explanation = explain_prescription_image(image_url)
            extracted_text = "Image processed using vision"
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        return ExtractionResponse(
            extracted_text=extracted_text,
            explanation=explanation,
            success=True
        )
    
    except Exception as e:
        return ExtractionResponse(
            extracted_text="",
            explanation="",
            success=False,
            error=str(e)
        )

@app.post("/ask")
async def ask_question(request: dict):
    """
    Answer a text-based question without file upload.
    """
    try:
        question = request.get("question", "")
        
        if not question:
            return {
                "answer": "Please ask me a question!",
                "success": True
            }
        
        # Use LLM to answer the question with medical context
        answer = answer_medical_question(question)
        
        return {
            "answer": answer,
            "success": True
        }
    
    except Exception as e:
        return {
            "answer": f"Sorry, I encountered an error: {str(e)}",
            "success": False
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

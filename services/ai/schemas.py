from pydantic import BaseModel
from typing import Optional

class ExtractionRequest(BaseModel):
    file_url: str
    file_type: str  # "pdf" or "image"

class ExtractionResponse(BaseModel):
    extracted_text: str
    explanation: str
    success: bool
    error: Optional[str] = None

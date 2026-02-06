import io
import requests
from pypdf import PdfReader
import fitz  # PyMuPDF
from PIL import Image

def extract_text_from_pdf(file_url: str) -> str:
    """Extract text from a PDF file."""
    try:
        response = requests.get(file_url)
        response.raise_for_status()
        
        pdf_file = io.BytesIO(response.content)
        reader = PdfReader(pdf_file)
        
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        if text.strip():
            return text
        
        # If no text extracted, try OCR approach with PyMuPDF
        return extract_text_from_pdf_as_images(file_url)
    
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")

def extract_text_from_pdf_as_images(file_url: str) -> str:
    """Convert PDF pages to images for vision-based extraction."""
    try:
        response = requests.get(file_url)
        response.raise_for_status()
        
        pdf_file = io.BytesIO(response.content)
        doc = fitz.open(stream=pdf_file, filetype="pdf")
        
        text = "PDF converted to images for vision processing:\n"
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap()
            text += f"Page {page_num + 1} rendered as image\n"
        
        return text
    
    except Exception as e:
        raise Exception(f"Error converting PDF to images: {str(e)}")

def get_image_url(file_url: str) -> str:
    """Return the image URL for vision processing."""
    return file_url

import os
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

def get_llm_client():
    """Initialize Azure OpenAI client."""
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    
    if not api_key or not endpoint:
        raise ValueError("Azure OpenAI credentials not configured")
    
    client = AzureOpenAI(
        api_key=api_key,
        api_version="2024-02-15-preview",
        azure_endpoint=endpoint
    )
    
    return client

def explain_prescription_text(text: str) -> str:
    """Use LLM to explain prescription text."""
    client = get_llm_client()
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    system_prompt = """You are a helpful medical assistant that explains prescriptions to patients in simple, clear language.
    
Your task:
1. Identify all medications mentioned
2. Explain what each medication is for
3. Explain dosage and frequency in simple terms
4. Mention any important warnings or side effects
5. Use simple language (avoid medical jargon)

Format your response clearly with sections."""
    
    user_prompt = f"""Please explain this prescription to me in simple terms:

{text}

Remember: I'm a patient, not a doctor. Use simple language."""
    
    try:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        raise Exception(f"Error calling Azure OpenAI: {str(e)}")

def explain_prescription_image(image_url: str) -> str:
    """Use GPT-4o Vision to explain prescription image."""
    client = get_llm_client()
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    system_prompt = """You are a helpful medical assistant that explains prescriptions to patients in simple, clear language.
    
Your task:
1. Read and identify all medications in the prescription image
2. Explain what each medication is for
3. Explain dosage and frequency in simple terms
4. Mention any important warnings or side effects
5. Use simple language (avoid medical jargon)

Format your response clearly with sections."""
    
    user_prompt = "Please read this prescription image and explain it to me in simple terms. Remember: I'm a patient, not a doctor."
    
    try:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        raise Exception(f"Error calling Azure OpenAI Vision: {str(e)}")

def answer_medical_question(question: str) -> str:
    """Use LLM to answer general medical questions."""
    client = get_llm_client()
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    system_prompt = """You are a specialized Medical Assistant AI focused on healthcare and medical topics.
    
Your role:
- Answer medical and health-related questions in simple, patient-friendly language
- Explain medications, symptoms, treatments, and health conditions clearly
- For NON-MEDICAL questions: Politely redirect by saying "I'm here to assist you with your medical health and healthcare questions. For other topics, I recommend consulting appropriate resources."
- Always add: "Note: I provide information only. For diagnosis or treatment, please consult a healthcare professional."
- Use simple language, avoid medical jargon
- Be empathetic and supportive

IMPORTANT: If the question is not related to health, medicine, symptoms, treatments, or prescriptions, kindly inform them of your specialization."""
    
    try:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.7,
            max_tokens=800
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        raise Exception(f"Error calling Azure OpenAI: {str(e)}")

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.rag import RAGPipeline

router = APIRouter()
rag_pipeline = None

def get_rag_pipeline():
    global rag_pipeline
    if rag_pipeline is None:
        try:
            # RAGPipeline handles Gemini API setup
            rag_pipeline = RAGPipeline()
        except ValueError as e:
            raise HTTPException(status_code=500, detail=str(e))
    return rag_pipeline

class ChatRequest(BaseModel):
    document_id: str = Field(..., description="The unique ID of the uploaded document")
    question: str = Field(..., description="The user's question about the document")

@router.post("/chat")
async def chat_with_document(request: ChatRequest):
    # Retrieve active RAG pipeline instance
    pipeline = get_rag_pipeline()
    
    try:
        response = pipeline.query_document(request.document_id, request.question)
        return response
    except FileNotFoundError as fnfe:
        raise HTTPException(
            status_code=404, 
            detail=f"Document storage not found. It may have expired or been deleted. Please re-upload your PDF."
        )
    except Exception as e:
        if "API_KEY" in str(e) or "api_key" in str(e).lower():
            raise HTTPException(
                status_code=500, 
                detail="Google Gemini API key is missing or invalid on the backend server."
            )
        raise HTTPException(status_code=500, detail=f"An error occurred during retrieval: {str(e)}")

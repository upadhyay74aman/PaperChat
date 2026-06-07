import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.services.pdf_parser import extract_chunks_from_pdf
from app.services.embeddings import Embedder
from app.services.vector_store import VectorStoreManager
from app.config import settings

router = APIRouter()

# Global dictionary to track document processing status in memory
document_status = {}

# Defer instantiation to handle potential missing configuration errors at request time
embedder = None
vector_store = VectorStoreManager()

def get_embedder():
    global embedder
    if embedder is None:
        try:
            embedder = Embedder()
        except ValueError as e:
            raise HTTPException(status_code=500, detail=str(e))
    return embedder

def process_document_background(doc_id: str, temp_file_path: str, filename: str):
    try:
        # 1. Parse PDF and extract overlapping chunks with page citations
        chunks = extract_chunks_from_pdf(temp_file_path, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
        
        if not chunks:
            document_status[doc_id] = {
                "status": "failed",
                "filename": filename,
                "error": "The uploaded PDF does not contain extractable text. Please upload a text-based PDF."
            }
            return
            
        # 2. Generate Embeddings for all text chunks
        texts = [chunk["text"] for chunk in chunks]
        active_embedder = get_embedder()
        embeddings = active_embedder.get_embeddings(texts)
        
        # 3. Create and save FAISS index + metadata mapping
        vector_store.save_vector_store(doc_id, embeddings, chunks)
        
        # 4. Mark status as completed
        document_status[doc_id] = {
            "status": "completed",
            "filename": filename,
            "total_chunks": len(chunks)
        }
        
    except Exception as e:
        error_msg = str(e)
        if "API_KEY" in str(e) or "api_key" in str(e).lower():
            error_msg = "Google Gemini API key is missing or invalid on the backend server."
        document_status[doc_id] = {
            "status": "failed",
            "filename": filename,
            "error": f"Error processing document: {error_msg}"
        }
    finally:
        # Clean up temporary file
        if os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass

@router.post("/upload")
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # 1. Validate file extension
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    doc_id = str(uuid.uuid4())
    temp_dir = os.path.join(settings.STORAGE_DIR, "temp")
    os.makedirs(temp_dir, exist_ok=True)
    temp_file_path = os.path.join(temp_dir, f"{doc_id}.pdf")
    
    try:
        # 2. Write file temporarily to disk for parsing
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Initialize status as processing
        document_status[doc_id] = {
            "status": "processing",
            "filename": file.filename
        }
        
        # 3. Queue the background processing job
        background_tasks.add_task(process_document_background, doc_id, temp_file_path, file.filename)
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "status": "processing"
        }
        
    except Exception as e:
        # Clean up if setup fails
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=f"Error starting upload job: {str(e)}")

@router.get("/documents/{doc_id}/status")
async def get_document_status(doc_id: str):
    if doc_id not in document_status:
        raise HTTPException(status_code=404, detail="Document status not found.")
    return document_status[doc_id]

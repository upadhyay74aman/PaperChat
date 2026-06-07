import google.generativeai as genai
from typing import List, Dict, Any
from app.config import settings
from app.services.embeddings import Embedder
from app.services.vector_store import VectorStoreManager

class RAGPipeline:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is not set.")
        
        # Initialize dependencies
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.embedder = Embedder()
        self.vector_store = VectorStoreManager()
        self.chat_model = settings.CHAT_MODEL

    def query_document(self, doc_id: str, question: str, k: int = 5) -> Dict[str, Any]:
        """
        Runs the full RAG process:
        1. Generates query vector embedding.
        2. Performs similarity search in FAISS.
        3. Formats the chunks into a prompt context.
        4. Invokes the Gemini Chat model.
        5. Formats the response with precise page citations.
        """
        # Step 1: Embed the user's question
        query_vector = self.embedder.get_embedding(question)
        
        # Step 2: Retrieve similar chunks
        retrieved_chunks = self.vector_store.search(doc_id, query_vector, k=k)
        
        if not retrieved_chunks:
            return {
                "answer": "No relevant text could be found in the uploaded document.",
                "citations": []
            }
            
        # Step 3: Format the context strings and prepare citation metadata
        context_parts = []
        citations = []
        
        for idx, chunk in enumerate(retrieved_chunks, start=1):
            citation_id = idx
            context_parts.append(f"Source [{citation_id}] (Page {chunk['page']}):\n{chunk['text']}")
            citations.append({
                "id": citation_id,
                "page": chunk["page"],
                "text": chunk["text"]
            })
            
        context_block = "\n\n".join(context_parts)
        
        # Step 4: Construct the system instructions and query prompt
        system_instruction = (
            "You are a helpful and precise document assistant. Answer the user's question, "
            "summarize, or generate questions based on the provided context. "
            "If the provided context does not contain enough relevant information to address the user's request, "
            "simply say 'I cannot find the answer in the document.' Do not make up any facts or use outside knowledge.\n\n"
            "Format citations inside your response if referencing specific facts. At the end of the sentence or phrase "
            "referencing a specific source, append the source identifier in brackets, for example: 'The quarterly revenue "
            "grew by 15% [1].' Make sure to use the source number corresponding to the context."
        )
        
        prompt = f"""
{system_instruction}

Context:
---
{context_block}
---

Question: {question}

Answer:"""

        # Step 5: Query Gemini API
        model = genai.GenerativeModel(self.chat_model)
        response = model.generate_content(prompt)
        
        return {
            "answer": response.text.strip(),
            "citations": citations
        }

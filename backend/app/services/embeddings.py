import google.generativeai as genai
from typing import List
from app.config import settings

class Embedder:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is not set.")
        
        # Configure the Google Generative AI client
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = settings.EMBEDDING_MODEL

    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text query.
        Uses task_type="retrieval_query" for optimal search performance.
        """
        response = genai.embed_content(
            model=self.model,
            content=text,
            task_type="retrieval_query"
        )
        return response['embedding']

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of document chunks.
        Splits request into batches to avoid exceeding API limits.
        Uses task_type="retrieval_document" for embedding documents.
        """
        if not texts:
            return []
            
        batch_size = 50  # Safe batch size to avoid hitting payloads or rate limits
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = genai.embed_content(
                model=self.model,
                content=batch,
                task_type="retrieval_document"
            )
            all_embeddings.extend(response['embedding'])
            
        return all_embeddings

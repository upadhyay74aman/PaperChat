import os
import json
import faiss
import numpy as np
from typing import List, Dict, Any, Tuple
from app.config import settings

class VectorStoreManager:
    def __init__(self):
        self.storage_dir = settings.STORAGE_DIR
        os.makedirs(self.storage_dir, exist_ok=True)

    def _get_doc_dir(self, doc_id: str) -> str:
        """Helper to get and create document storage path."""
        doc_dir = os.path.join(self.storage_dir, doc_id)
        os.makedirs(doc_dir, exist_ok=True)
        return doc_dir

    def save_vector_store(self, doc_id: str, embeddings: List[List[float]], chunks: List[Dict[str, Any]]) -> None:
        """
        Creates a FAISS index from embeddings and saves it along with chunk metadata.
        """
        doc_dir = self._get_doc_dir(doc_id)
        
        # Convert embeddings to float32 numpy array
        vectors = np.array(embeddings).astype('float32')
        dimension = vectors.shape[1]
        
        # Initialize L2 distance FAISS index
        index = faiss.IndexFlatL2(dimension)
        index.add(vectors)
        
        # Save FAISS index file
        index_path = os.path.join(doc_dir, "index.faiss")
        faiss.write_index(index, index_path)
        
        # Save corresponding text chunks with their page mappings
        metadata_path = os.path.join(doc_dir, "chunks.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)

    def load_vector_store(self, doc_id: str) -> Tuple[Any, List[Dict[str, Any]]]:
        """
        Loads the FAISS index and metadata chunks from disk.
        """
        doc_dir = os.path.join(self.storage_dir, doc_id)
        index_path = os.path.join(doc_dir, "index.faiss")
        metadata_path = os.path.join(doc_dir, "chunks.json")
        
        if not os.path.exists(index_path) or not os.path.exists(metadata_path):
            raise FileNotFoundError(f"Vector store not found for document ID: {doc_id}")
            
        index = faiss.read_index(index_path)
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
            
        return index, chunks

    def search(self, doc_id: str, query_embedding: List[float], k: int = 5) -> List[Dict[str, Any]]:
        """
        Queries FAISS for top-k document chunks closest to the query embedding.
        """
        index, chunks = self.load_vector_store(doc_id)
        
        # Convert query embedding list to 2D numpy array
        query_vector = np.array([query_embedding]).astype('float32')
        
        # Query FAISS
        k = min(k, len(chunks))
        distances, indices = index.search(query_vector, k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1 or idx >= len(chunks):
                continue
            
            chunk_info = chunks[idx].copy()
            chunk_info["distance"] = float(dist)
            results.append(chunk_info)
            
        return results

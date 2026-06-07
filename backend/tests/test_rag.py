import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Ensure app is in Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Set dummy environment variables for config initialization
os.environ["GEMINI_API_KEY"] = "AIzaSyFakeKeyForTesting12345"
os.environ["STORAGE_DIR"] = "test_storage"

from app.services.pdf_parser import extract_chunks_from_pdf
from app.services.vector_store import VectorStoreManager
from app.services.rag import RAGPipeline


class TestRAGPipeline(unittest.TestCase):
    
    def setUp(self):
        self.vector_store = VectorStoreManager()
        self.doc_id = "test-doc-123"
        self.test_chunks = [
            {"text": "Photosynthesis is the process used by plants to convert light energy into chemical energy.", "page": 1, "chunk_index": 0},
            {"text": "The chemical energy is stored in carbohydrate molecules, such as sugars.", "page": 1, "chunk_index": 1},
            {"text": "FAISS is a library for efficient similarity search and clustering of dense vectors.", "page": 2, "chunk_index": 2}
        ]
        
    def tearDown(self):
        # Clean up test storage files
        import shutil
        if os.path.exists("test_storage"):
            shutil.rmtree("test_storage")

    @patch('app.services.pdf_parser.PdfReader')
    def test_pdf_parser_chunking(self, mock_pdf_reader):
        # Setup mock PDF pages
        mock_page_1 = MagicMock()
        mock_page_1.extract_text.return_value = "Page 1 content. This is a sentence. This is another sentence."
        mock_page_2 = MagicMock()
        mock_page_2.extract_text.return_value = "Page 2 content. Hello world."
        
        mock_reader_instance = MagicMock()
        mock_reader_instance.pages = [mock_page_1, mock_page_2]
        mock_pdf_reader.return_value = mock_reader_instance
        
        # Test extraction
        chunks = extract_chunks_from_pdf("dummy.pdf", chunk_size=50, chunk_overlap=10)
        
        self.assertTrue(len(chunks) > 0)
        self.assertEqual(chunks[0]["page"], 1)
        self.assertIn("Page 1", chunks[0]["text"])

    def test_vector_store_save_and_search(self):
        # Create mock 768-dim embeddings
        mock_embeddings = [
            [0.1] * 768,
            [0.2] * 768,
            [0.9] * 768
        ]
        
        # Save to vector store
        self.vector_store.save_vector_store(self.doc_id, mock_embeddings, self.test_chunks)
        
        # Verify files were created
        self.assertTrue(os.path.exists(os.path.join("test_storage", self.doc_id, "index.faiss")))
        self.assertTrue(os.path.exists(os.path.join("test_storage", self.doc_id, "chunks.json")))
        
        # Load and Search
        query_embedding = [0.12] * 768
        results = self.vector_store.search(self.doc_id, query_embedding, k=2)
        
        self.assertEqual(len(results), 2)
        # The first embedding is closest to [0.12]*768
        self.assertEqual(results[0]["chunk_index"], 0)
        self.assertIn("Photosynthesis", results[0]["text"])

    @patch('app.services.embeddings.Embedder.get_embedding')
    @patch('google.generativeai.GenerativeModel')
    def test_rag_pipeline_query(self, mock_gen_model, mock_get_embedding):
        # Mock embeddings and LLM response
        mock_get_embedding.return_value = [0.1] * 768
        
        mock_response = MagicMock()
        mock_response.text = "According to the document, photosynthesis converts light to chemical energy [1]."
        
        mock_model_instance = MagicMock()
        mock_model_instance.generate_content.return_value = mock_response
        mock_gen_model.return_value = mock_model_instance
        
        # Seed the FAISS store first
        mock_embeddings = [[0.1] * 768] * 3
        self.vector_store.save_vector_store(self.doc_id, mock_embeddings, self.test_chunks)
        
        # Run pipeline
        pipeline = RAGPipeline()
        res = pipeline.query_document(self.doc_id, "What is photosynthesis?")
        
        self.assertIn("photosynthesis converts light", res["answer"])
        self.assertEqual(len(res["citations"]), 3)
        self.assertEqual(res["citations"][0]["id"], 1)
        self.assertEqual(res["citations"][0]["page"], 1)


if __name__ == '__main__':
    unittest.main()

import re
from typing import List, Dict, Any
from pypdf import PdfReader

def extract_chunks_from_pdf(pdf_file_path: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Dict[str, Any]]:
    """
    Extracts text from a PDF file and splits it into smaller overlapping chunks.
    Preserves page numbers for source citations.
    
    Returns:
        List of dicts containing chunk text, page number, and chunk index.
        Example: [{"text": "...", "page": 1, "chunk_index": 0}]
    """
    reader = PdfReader(pdf_file_path)
    chunks = []
    chunk_index = 0
    
    for page_idx, page in enumerate(reader.pages):
        page_num = page_idx + 1
        text = page.extract_text() or ""
        
        # Clean formatting, replace multiple whitespaces with a single space
        text = re.sub(r'\s+', ' ', text).strip()
        if not text:
            continue
            
        # If the page text is smaller than chunk_size, add it as a single chunk
        if len(text) <= chunk_size:
            chunks.append({
                "text": text,
                "page": page_num,
                "chunk_index": chunk_index
            })
            chunk_index += 1
            continue
            
        # Slid-window chunking on the page text
        start = 0
        while start < len(text):
            # Target endpoint
            end = start + chunk_size
            
            # If we're not at the very end, try to align to the end of a sentence
            if end < len(text):
                # Search for sentence boundaries (.!? followed by whitespace) in a 100-character window
                boundary_match = re.search(r'[.!?]\s', text[end:end+100])
                if boundary_match:
                    end += boundary_match.end()
            
            chunk_text = text[start:end].strip()
            
            # Only add non-empty chunks
            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page_num,
                    "chunk_index": chunk_index
                })
                chunk_index += 1
            
            # Advance start by chunk_size minus overlap
            start = end - chunk_overlap
            
            # Prevent infinite loop or very small final fragments
            if start >= len(text) - chunk_overlap:
                break
                
    return chunks

from .pdf_processor import PDFProcessor
from .vector_store import VectorStore
from .config import settings
from typing import List, Dict

class MCPClient:
    def __init__(self, server_command: List[str] = None):
        self.vector_store = VectorStore(settings.qdrant_url, settings.qdrant_api_key)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def extract_pdf_text(self, pdf_path: str) -> str:
        processor = PDFProcessor(pdf_path)
        return processor.extract_text()
    
    async def search_documents(self, query: str, limit: int = 5) -> List[Dict]:
        return self.vector_store.search(query, limit)
    
    async def process_and_store_pdf(self, pdf_path: str) -> str:
        processor = PDFProcessor(pdf_path)
        text = processor.extract_text()
        chunks = processor.chunk_text(text)
        metadata = [{"source": pdf_path, "chunk_id": i} for i in range(len(chunks))]
        self.vector_store.add_documents(chunks, metadata)
        return f"Processado {len(chunks)} chunks"
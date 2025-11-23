import PyPDF2
from typing import List, Dict
from pathlib import Path

class PDFProcessor:
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
    
    def extract_text(self) -> str:
        """Extrai texto completo do PDF"""
        with open(self.pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    def extract_pages(self) -> List[Dict[str, any]]:
        """Extrai texto por página com metadados"""
        pages = []
        with open(self.pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for i, page in enumerate(reader.pages):
                pages.append({
                    "page_number": i + 1,
                    "text": page.extract_text(),
                    "metadata": {
                        "file_name": self.pdf_path.name,
                        "total_pages": len(reader.pages)
                    }
                })
        return pages
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Divide texto em chunks para vetorização"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        return chunks
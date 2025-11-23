import asyncio
from pathlib import Path

import uvicorn

from src.config import settings


async def initialize_system():
    """Inicializa o sistema processando PDFs da pasta dados"""
    from src.pdf_processor import PDFProcessor
    from src.vector_store import VectorStore
    
    dados_path = Path("dados")
    if dados_path.exists():
        pdf_files = list(dados_path.glob("*.pdf"))
        if pdf_files:
            print(f"Encontrados {len(pdf_files)} arquivos PDF para processar...")
            
            vector_store = VectorStore(settings.qdrant_url, settings.qdrant_api_key)
            
            for pdf_file in pdf_files:
                try:
                    print(f"Processando {pdf_file.name}...")
                    processor = PDFProcessor(str(pdf_file))
                    text = processor.extract_text()
                    chunks = processor.chunk_text(text)
                    metadata = [{"source": str(pdf_file), "chunk_id": i} for i in range(len(chunks))]
                    vector_store.add_documents(chunks, metadata)
                    print(f"✓ {pdf_file.name}: Processado {len(chunks)} chunks")
                except Exception as e:
                    print(f"✗ Erro ao processar {pdf_file.name}: {e}")
        else:
            print("Nenhum arquivo PDF encontrado na pasta dados/")
    else:
        print("Pasta dados/ não encontrada")

def main():
    """Função principal"""
    print("🚀 Iniciando MCP PDF Processor...")
    print(f"📊 Qdrant URL: {settings.qdrant_url}")
    print(f"🌐 API Port: {settings.api_port}")
    
    # Inicializar sistema
    try:
        asyncio.run(initialize_system())
    except Exception as e:
        print(f"⚠️  Erro na inicialização: {e}")
    
    # Iniciar API
    print("🔥 Iniciando servidor FastAPI...")
    uvicorn.run(
        "src.api:app",
        host="0.0.0.0",
        port=settings.api_port,
        reload=True
    )

if __name__ == "__main__":
    main()
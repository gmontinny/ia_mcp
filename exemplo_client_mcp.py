#!/usr/bin/env python3
"""
Exemplo de uso direto do Cliente MCP
"""
import asyncio
from src.mcp_client import MCPClient

async def exemplo_uso_client():
    """Demonstra como usar o cliente MCP diretamente"""
    
    # Criar cliente MCP
    async with MCPClient() as client:
        
        # 1. Processar e armazenar PDF
        print("1. Processando PDF...")
        resultado = await client.process_and_store_pdf("dados/RASEAM-2025-FINAL-WEB.pdf")
        print(f"✓ {resultado}")
        
        # 2. Extrair texto de PDF
        print("\n2. Extraindo texto...")
        texto = await client.extract_pdf_text("dados/RASEAM-2025-FINAL-WEB.pdf")
        print(f"✓ Texto extraído: {len(texto)} caracteres")
        print(f"Primeiros 200 chars: {texto[:200]}...")
        
        # 3. Buscar documentos similares
        print("\n3. Buscando documentos...")
        resultados = await client.search_documents("RASEAM 2025", limit=3)
        print(f"✓ Encontrados {len(resultados)} documentos:")
        
        for i, doc in enumerate(resultados, 1):
            print(f"  {i}. Score: {doc['score']:.3f}")
            print(f"     Texto: {doc['text'][:100]}...")
            print(f"     Fonte: {doc['metadata'].get('source', 'N/A')}")

if __name__ == "__main__":
    print("🔧 Exemplo de uso do Cliente MCP")
    print("=" * 50)
    
    try:
        asyncio.run(exemplo_uso_client())
        print("\n✅ Exemplo concluído com sucesso!")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
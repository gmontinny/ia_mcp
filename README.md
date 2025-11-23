# MCP PDF Processor

Aplicação que explora a arquitetura MCP (Model Context Protocol) para processar PDFs, vetorizar conteúdo e integrar com APIs de IA.

## Arquitetura

- **Servidor MCP**: Processa PDFs e gerencia banco vetorial (execução local)
- **Cliente MCP**: Interface para comunicação com o servidor
- **API FastAPI**: Endpoints REST para interação externa
- **Qdrant**: Banco vetorial para busca semântica
- **IA**: Integração com OpenAI GPT-4o-mini e Gemini Pro

## Configuração

1. Configure as chaves de API no arquivo `.env`:
```bash
OPENAI_API_KEY=sua-chave-openai
GEMINI_API_KEY=sua-chave-gemini
QDRANT_URL=http://localhost:6333
API_PORT=8000
```

2. Inicie o Qdrant:
```bash
docker-compose up -d
```

3. Instale dependências:
```bash
pip install -r requirements.txt
```

**Nota**: Se houver conflitos de versão, reinstale forçadamente:
```bash
pip install -r requirements.txt --force-reinstall
docker-compose down && docker-compose up -d
```

## Uso

### Iniciar aplicação
```bash
python main.py
```

A aplicação automaticamente:
- Processa todos os PDFs da pasta `dados/`
- Vetoriza e armazena no Qdrant
- Inicia API REST na porta 8000

### Endpoints da API

#### `GET /` - Informações da API
```bash
curl http://localhost:8000/
```
```json
{"message": "MCP PDF Processor API", "version": "1.0.0"}
```

#### `GET /health` - Status da aplicação
```bash
curl http://localhost:8000/health
```
```json
{"status": "healthy", "qdrant_url": "http://localhost:6333"}
```

#### `POST /process-pdf` - Processa PDF específico
```bash
curl -X POST "http://localhost:8000/process-pdf?pdf_path=dados/documento.pdf"
```
```json
{"status": "success", "message": "Processado 45 chunks"}
```

#### `POST /extract-text` - Extrai texto de PDF
```bash
curl -X POST "http://localhost:8000/extract-text?pdf_path=dados/documento.pdf"
```
```json
{"status": "success", "text": "Texto completo do PDF..."}
```

#### `POST /search` - Busca documentos
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "RASEAM 2025", "limit": 3}'
```
```json
{
  "results": [
    {
      "id": "uuid",
      "score": 0.95,
      "text": "Texto do documento...",
      "metadata": {"source": "dados/doc.pdf", "chunk_id": 0}
    }
  ]
}
```

#### `POST /search` - Busca com IA
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "RASEAM 2025", "limit": 3, "use_ai": "both"}'
```
```json
{
  "results": [...],
  "ai_response": {
    "openai": "Resposta do GPT-4o-mini...",
    "gemini": "Resposta do Gemini Pro..."
  }
}
```

#### `POST /ai-query` - Consulta IA com contexto
```bash
curl -X POST http://localhost:8000/ai-query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Qual o tema principal?", "use_context": true, "model": "openai"}'
```
```json
{
  "response": {
    "openai": "O tema principal é..."
  }
}
```

### Exemplos Python

```python
import requests

# 1. Verificar status
response = requests.get("http://localhost:8000/health")
print(response.json())

# 2. Processar PDF
response = requests.post(
    "http://localhost:8000/process-pdf",
    params={"pdf_path": "dados/documento.pdf"}
)
print(response.json())

# 3. Buscar documentos
response = requests.post("http://localhost:8000/search", json={
    "query": "RASEAM 2025",
    "limit": 5
})
results = response.json()["results"]
print(f"Encontrados {len(results)} documentos")

# 4. Buscar com IA
response = requests.post("http://localhost:8000/search", json={
    "query": "principais tópicos",
    "limit": 3,
    "use_ai": "both"
})
ai_responses = response.json()["ai_response"]
print(f"OpenAI: {ai_responses['openai']}")
print(f"Gemini: {ai_responses['gemini']}")

# 5. Consulta direta IA
response = requests.post("http://localhost:8000/ai-query", json={
    "prompt": "Resuma os pontos principais",
    "use_context": True,
    "model": "both"
})
print(response.json()["response"])
```

### Usar Cliente MCP Diretamente

```python
# exemplo_client_mcp.py
import asyncio
from src.mcp_client import MCPClient

async def main():
    async with MCPClient() as client:
        # Processar PDF
        result = await client.process_and_store_pdf("dados/documento.pdf")
        print(result)
        
        # Buscar documentos
        docs = await client.search_documents("sua consulta", limit=5)
        print(f"Encontrados {len(docs)} documentos")
        
        # Extrair texto
        text = await client.extract_pdf_text("dados/documento.pdf")
        print(f"Texto: {len(text)} caracteres")

asyncio.run(main())
```

### Testar a API

```bash
python test_api.py
```

### Exemplo Completo do Cliente MCP

```bash
python exemplo_client_mcp.py
```

## Estrutura do Projeto

```
ia_mcp/
├── dados/                  # PDFs para processamento automático
├── src/
│   ├── api.py             # FastAPI endpoints
│   ├── mcp_server.py      # Servidor MCP (local)
│   ├── mcp_client.py      # Cliente MCP
│   ├── ai_clients.py      # Clientes OpenAI/Gemini
│   ├── pdf_processor.py   # Processamento de PDF
│   ├── vector_store.py    # Gerenciamento Qdrant
│   └── config.py          # Configurações
├── docker-compose.yml     # Qdrant v1.7.0 container
├── main.py               # Ponto de entrada
├── test_api.py           # Testes da API
├── exemplo_client_mcp.py  # Exemplo cliente MCP
├── requirements.txt      # Dependências (compatíveis)
└── .env                  # Variáveis de ambiente
```

## Versões Testadas

- **Qdrant**: v1.7.0 (Docker + Client)
- **FastAPI**: ≥ 0.110.0
- **OpenAI**: ≥ 1.12.0
- **Gemini**: ≥ 0.4.0
- **MCP**: ≥ 1.0.0

## Troubleshooting

### Erro de compatibilidade Qdrant
Se encontrar erros como `'QdrantClient' object has no attribute 'search'`:

1. **Reinstale dependências**:
```bash
pip install -r requirements.txt --force-reinstall
```

2. **Reinicie Qdrant**:
```bash
docker-compose down
docker-compose up -d
```

3. **Reinicie aplicação**:
```bash
python main.py
```

### Erro de chaves de API
Se encontrar erros de autenticação:
- Verifique se o arquivo `.env` existe
- Configure suas chaves reais da OpenAI e Gemini
- A aplicação funciona sem as chaves (com mensagens informativas)

### Erro de processamento PDF
Se o PDF não for processado:
- Verifique se o arquivo existe na pasta `dados/`
- Certifique-se que o Qdrant está rodando (`docker ps`)
- Teste o endpoint `/health` primeiro

## Funcionalidades

✅ **Processamento automático** de PDFs na inicialização
✅ **Vetorização** com SentenceTransformers
✅ **Busca semântica** com Qdrant
✅ **Integração dupla IA** - OpenAI + Gemini
✅ **API REST completa** com FastAPI
✅ **Arquitetura MCP** - servidor/cliente local
✅ **Chunking inteligente** de documentos
✅ **Respostas contextualizadas** da IA
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Dict, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .mcp_client import MCPClient
from .ai_clients import AIClients
from .config import settings

app = FastAPI(title="MCP PDF Processor API", version="1.0.0")

class QueryRequest(BaseModel):
    query: str
    limit: Optional[int] = 5
    use_ai: Optional[str] = None  # "openai", "gemini", "both"

class AIQueryRequest(BaseModel):
    prompt: str
    use_context: Optional[bool] = True
    model: Optional[str] = "both"  # "openai", "gemini", "both"

ai_clients = None

def get_ai_clients():
    global ai_clients
    if ai_clients is None:
        ai_clients = AIClients()
    return ai_clients

@app.get("/")
async def root():
    return {"message": "MCP PDF Processor API", "version": "1.0.0"}

@app.post("/process-pdf")
async def process_pdf(pdf_path: str):
    """Processa PDF e armazena no banco vetorial"""
    try:
        async with MCPClient() as client:
            result = await client.process_and_store_pdf(pdf_path)
            return {"status": "success", "message": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/extract-text")
async def extract_text(pdf_path: str):
    """Extrai texto de PDF"""
    try:
        async with MCPClient() as client:
            text = await client.extract_pdf_text(pdf_path)
            return {"status": "success", "text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
async def search_documents(request: QueryRequest):
    """Busca documentos similares"""
    try:
        async with MCPClient() as client:
            results = await client.search_documents(request.query, request.limit)
            
            if request.use_ai:
                context = "\n".join([r["text"] for r in results[:3]])
                
                clients = get_ai_clients()
                if request.use_ai == "openai":
                    ai_response = await clients.query_openai(request.query, context)
                    return {"results": results, "ai_response": {"openai": ai_response}}
                elif request.use_ai == "gemini":
                    ai_response = await clients.query_gemini(request.query, context)
                    return {"results": results, "ai_response": {"gemini": ai_response}}
                elif request.use_ai == "both":
                    ai_responses = await clients.compare_responses(request.query, context)
                    return {"results": results, "ai_response": ai_responses}
            
            return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai-query")
async def ai_query(request: AIQueryRequest):
    """Consulta direta aos modelos de IA"""
    try:
        context = None
        if request.use_context:
            async with MCPClient() as client:
                search_results = await client.search_documents(request.prompt, 3)
                context = "\n".join([r["text"] for r in search_results])
        
        clients = get_ai_clients()
        if request.model == "openai":
            response = await clients.query_openai(request.prompt, context)
            return {"response": {"openai": response}}
        elif request.model == "gemini":
            response = await clients.query_gemini(request.prompt, context)
            return {"response": {"gemini": response}}
        else:
            responses = await clients.compare_responses(request.prompt, context)
            return {"response": responses}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "qdrant_url": settings.qdrant_url}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.api_port)
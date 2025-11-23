import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from .pdf_processor import PDFProcessor
from .vector_store import VectorStore
from .config import settings

class MCPServer:
    def __init__(self):
        self.server = Server("pdf-processor")
        self.vector_store = VectorStore(settings.qdrant_url, settings.qdrant_api_key)
        self._setup_tools()
    
    def _setup_tools(self):
        @self.server.list_tools()
        async def list_tools():
            return [
                Tool(
                    name="extract_pdf_text",
                    description="Extrai texto de PDF",
                    inputSchema={
                        "type": "object",
                        "properties": {"pdf_path": {"type": "string"}},
                        "required": ["pdf_path"]
                    }
                ),
                Tool(
                    name="search_documents",
                    description="Busca documentos",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"},
                            "limit": {"type": "integer", "default": 5}
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="process_and_store_pdf",
                    description="Processa e armazena PDF",
                    inputSchema={
                        "type": "object",
                        "properties": {"pdf_path": {"type": "string"}},
                        "required": ["pdf_path"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict):
            if name == "extract_pdf_text":
                processor = PDFProcessor(arguments["pdf_path"])
                text = processor.extract_text()
                return [TextContent(type="text", text=text)]
            
            elif name == "search_documents":
                results = self.vector_store.search(arguments["query"], arguments.get("limit", 5))
                return [TextContent(type="text", text=json.dumps(results, indent=2))]
            
            elif name == "process_and_store_pdf":
                processor = PDFProcessor(arguments["pdf_path"])
                text = processor.extract_text()
                chunks = processor.chunk_text(text)
                metadata = [{"source": arguments["pdf_path"], "chunk_id": i} for i in range(len(chunks))]
                ids = self.vector_store.add_documents(chunks, metadata)
                return [TextContent(type="text", text=f"Processado {len(chunks)} chunks")]
    
    async def run(self):
        async with stdio_server() as streams:
            await self.server.run(*streams)

if __name__ == "__main__":
    server = MCPServer()
    asyncio.run(server.run())
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import uuid

class VectorStore:
    def __init__(self, url: str, api_key: Optional[str] = None):
        self.client = QdrantClient(url=url, api_key=api_key, prefer_grpc=False)
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.collection_name = "pdf_documents"
        self._ensure_collection()
    
    def _ensure_collection(self):
        """Cria coleção se não existir"""
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
    
    def add_documents(self, texts: List[str], metadata: List[Dict] = None) -> List[str]:
        """Adiciona documentos à coleção"""
        if metadata is None:
            metadata = [{}] * len(texts)
        
        embeddings = self.encoder.encode(texts)
        points = []
        ids = []
        
        for i, (text, embedding, meta) in enumerate(zip(texts, embeddings, metadata)):
            point_id = str(uuid.uuid4())
            ids.append(point_id)
            points.append(PointStruct(
                id=point_id,
                vector=embedding.tolist(),
                payload={"text": text, **meta}
            ))
        
        self.client.upsert(collection_name=self.collection_name, points=points)
        return ids
    
    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Busca documentos similares"""
        query_embedding = self.encoder.encode([query])[0]
        
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding.tolist(),
            limit=limit
        )
        
        return [
            {
                "id": result.id,
                "score": result.score,
                "text": result.payload["text"],
                "metadata": {k: v for k, v in result.payload.items() if k != "text"}
            }
            for result in results
        ]
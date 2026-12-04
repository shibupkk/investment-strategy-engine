import os
from typing import List
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from openai import AsyncOpenAI

class InternalKnowledgeStore:
    def __init__(self, collection_name: str = "corporate_strategy_docs"):
        qdrant_url = os.getenv("QDRANT_URL", ":memory:")
        self.client = AsyncQdrantClient(location=qdrant_url)
        self.openai = AsyncOpenAI()
        self.collection_name = collection_name
        self.vector_size = 1536  # text-embedding-3-small

    async def initialize_and_seed(self):
        """Creates collection and seeds mock internal corporate research documents."""
        collections = await self.client.get_collections()
        exists = any(c.name == self.collection_name for c in collections.collections)

        if not exists:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE),
            )

            seed_docs = [
                {
                    "id": 1,
                    "company": "Vertex Robotics",
                    "text": "Internal Audit Q2 2026: Vertex Robotics holds $120M in cash reserves. Supply chain bottlenecks in EU semiconductor sourcing could delay Q4 hardware shipments by 6 weeks."
                },
                {
                    "id": 2,
                    "company": "Vertex Robotics",
                    "text": "M&A Strategy Memo: Vertex Robotics is evaluating a $30M acquisition of an APAC edge-AI startup to accelerate regional enterprise adoption."
                }
            ]

            points = []
            for doc in seed_docs:
                emb = await self._get_embedding(doc["text"])
                points.append(
                    PointStruct(
                        id=doc["id"],
                        vector=emb,
                        payload={"company": doc["company"], "text": doc["text"]}
                    )
                )
            await self.client.upsert(collection_name=self.collection_name, points=points)

    async def _get_embedding(self, text: str) -> List[float]:
        resp = await self.openai.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return resp.data[0].embedding

    async def search(self, query: str, limit: int = 3) -> List[str]:
        query_vector = await self._get_embedding(query)
        results = await self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [hit.payload["text"] for hit in results if hit.payload]

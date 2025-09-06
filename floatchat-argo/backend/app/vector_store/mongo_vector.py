"""
MongoDB Atlas Vector Search wrapper (for production).

- Uses motor.motor_asyncio async client (assumes you already have MongoDB connection code).
- Provides insert_vector(doc_id, embedding, metadata), search(embedding, top_k).
- This implementation assumes your MongoDB cluster supports 'vector' search via Atlas Vector Search (or $nearVector).
"""
import logging
from typing import Dict, Any, List, Tuple, Optional

import numpy as np
from motor.motor_asyncio import AsyncIOMotorClient

from app.config import settings

logger = logging.getLogger(__name__)

MONGO_URI = getattr(settings, "MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = getattr(settings, "MONGO_DB", "argo_db")
MONGO_VECTOR_COLL = getattr(settings, "MONGO_VECTOR_COLL", "vector_store")


class MongoVectorStore:
    def __init__(self, uri: str = None, db_name: str = None, coll_name: str = None):
        self.client = AsyncIOMotorClient(uri or MONGO_URI)
        self.db = self.client[db_name or MONGO_DB]
        self.coll = self.db[coll_name or MONGO_VECTOR_COLL]

    async def insert_vector(self, doc_id: str, embedding: List[float], metadata: Dict[str, Any]) -> bool:
        # Store embedding as list; in Atlas you can create vector index on this field
        try:
            record = {"_id": doc_id, "embedding": embedding, "metadata": metadata}
            await self.coll.replace_one({"_id": doc_id}, record, upsert=True)
            return True
        except Exception as e:
            logger.error(f"MongoVector insert failed for {doc_id}: {e}")
            return False

    async def search(self, embedding: List[float], top_k: int = 5, embedding_field: str = "embedding") -> List[Tuple[Dict[str, Any], float]]:
        """
        Example using Atlas Search $search with $knnBeta or $nearVector depending on server version.
        If Atlas Search is not available, this will fall back to a brute-force cosine implemented in Python
        (only for small collections).
        """
        try:
            # Try Atlas Search nearVector (Atlas-specific)
            pipeline = [
                {
                    "$search": {
                        "knnBeta": {
                            "vector": embedding,
                            "path": embedding_field,
                            "k": top_k
                        }
                    }
                },
                {"$limit": top_k},
                {"$project": {"metadata": 1, "score": {"$meta": "searchScore"}}}
            ]
            cursor = self.coll.aggregate(pipeline)
            results = []
            async for doc in cursor:
                results.append((doc.get("metadata"), float(doc.get("score", 0.0))))
            if results:
                return results
        except Exception as e:
            logger.debug(f"Atlas vector search failed or not available: {e}")

        # Fallback: brute-force (only for small collections)
        try:
            docs = await self.coll.find({}, {"embedding": 1, "metadata": 1}).to_list(length=1000)
            if not docs:
                return []
            emb_arr = np.array([d["embedding"] for d in docs], dtype=np.float32)
            q = np.array(embedding, dtype=np.float32)
            # cosine similarity
            emb_norms = np.linalg.norm(emb_arr, axis=1)
            emb_norms[emb_norms == 0] = 1.0
            emb_arr = emb_arr / emb_norms[:, None]
            q = q / (np.linalg.norm(q) or 1.0)
            sims = emb_arr.dot(q)
            top_idx = sims.argsort()[-top_k:][::-1]
            results = []
            for idx in top_idx:
                results.append((docs[int(idx)]["metadata"], float(sims[int(idx)])))
            return results
        except Exception as e:
            logger.error(f"MongoVector fallback search failed: {e}")
            return []

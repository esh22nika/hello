# =====================================================================================
# FILE: backend/app/embeddings/encoder.py
# PURPOSE: Embedding service with HuggingFace integration (sync + async)
# =====================================================================================

import logging
import asyncio
from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

logger = logging.getLogger(__name__)

class EmbeddingService:
    """HuggingFace-based embedding service for oceanographic text."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None  # lazy load
        logger.info(f"EmbeddingService initialized (model={model_name}, device={self.device})")

    def _load_model(self):
        """Load the sentence transformer model (if not already loaded)."""
        if self.model is None:
            try:
                self.model = SentenceTransformer(self.model_name, device=self.device)
                logger.info(f"Loaded embedding model '{self.model_name}' on {self.device}")
            except Exception as e:
                logger.exception(f"Failed to load embedding model '{self.model_name}': {e}")
                raise

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings (synchronous)."""
        if not texts:
            return []

        self._load_model()
        try:
            embeddings = self.model.encode(
                texts,
                normalize_embeddings=True,
                show_progress_bar=False,
                convert_to_numpy=True
            )
            return embeddings.tolist()
        except Exception as e:
            logger.exception(f"Embedding generation failed: {e}")
            raise

    async def embed_async(self, texts: List[str]) -> List[List[float]]:
        """Async wrapper for embedding generation."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.embed, texts)


# -------------------------------------------------------------------------
# Global singleton
# -------------------------------------------------------------------------
_embedding_service: Union[EmbeddingService, None] = None

def get_embedding_service() -> EmbeddingService:
    """Get or initialize global embedding service instance."""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service

# -------------------------------------------------------------------------
# Convenience functions
# -------------------------------------------------------------------------

def embed_texts_sync(texts: List[str]) -> List[List[float]]:
    """Synchronously embed multiple texts."""
    service = get_embedding_service()
    return service.embed(texts)

async def embed_texts_async(texts: List[str]) -> List[List[float]]:
    """Asynchronously embed multiple texts."""
    service = get_embedding_service()
    return await service.embed_async(texts)

def embed_single_text_sync(text: str) -> List[float]:
    """Synchronously embed a single text string."""
    embeddings = embed_texts_sync([text])
    return embeddings[0] if embeddings else []

async def embed_single_text_async(text: str) -> List[float]:
    """Asynchronously embed a single text string."""
    embeddings = await embed_texts_async([text])
    return embeddings[0] if embeddings else []

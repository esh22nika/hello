# backend/app/embeddings/__init__.py

from .encoder import (
    embed_texts_async as embed_texts,   # default export is async
    embed_texts_sync,
    embed_single_text_async,
    embed_single_text_sync,
    get_embedding_service,
    EmbeddingService
)

__all__ = [
    "embed_texts",          # async alias
    "embed_texts_sync",
    "embed_single_text_async",
    "embed_single_text_sync",
    "get_embedding_service",
    "EmbeddingService",
]

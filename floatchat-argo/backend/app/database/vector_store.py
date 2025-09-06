# =====================================================================================
# FILE: backend/app/database/vector_store.py
# PURPOSE: FAISS vector store operations
# =====================================================================================

import logging
import asyncio
import numpy as np
import faiss
import pickle
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

logger = logging.getLogger(__name__)

class FaissVectorStore:
    """FAISS-based vector store for embeddings."""
    
    def __init__(self, dimension: int, index_path: str):
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.metadata_path = self.index_path.with_suffix('.metadata.json')
        
        self.index: Optional[faiss.Index] = None
        self.metadata: List[Dict[str, Any]] = []
        
        # Ensure directory exists
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
    
    async def load(self) -> bool:
        """Load existing FAISS index and metadata."""
        try:
            if self.index_path.exists():
                # Load FAISS index
                self.index = faiss.read_index(str(self.index_path))
                
                # Load metadata
                if self.metadata_path.exists():
                    with open(self.metadata_path, 'r', encoding='utf-8') as f:
                        self.metadata = json.load(f)
                
                logger.info(f"Loaded FAISS index with {len(self.metadata)} vectors")
                return True
            else:
                # Create new index
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
                self.metadata = []
                logger.info("Created new FAISS index")
                return True
                
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            return False
    
    async def add_vectors(self, embeddings: List[List[float]], metadata_list: List[Dict[str, Any]]):
        """Add vectors to the index."""
        if not self.index:
            await self.load()
        
        try:
            # Convert to numpy array and normalize
            vectors = np.array(embeddings, dtype=np.float32)
            faiss.normalize_L2(vectors)  # Normalize for cosine similarity
            
            # Add to FAISS index
            self.index.add(vectors)
            
            # Add metadata
            self.metadata.extend(metadata_list)
            
            logger.debug(f"Added {len(embeddings)} vectors to index")
            
        except Exception as e:
            logger.error(f"Failed to add vectors: {e}")
            raise
    
    async def search(self, query_vector: List[float], top_k: int = 5, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search for similar vectors."""
        if not self.index or len(self.metadata) == 0:
            return []
        
        try:
            # Normalize query vector
            query = np.array([query_vector], dtype=np.float32)
            faiss.normalize_L2(query)
            
            # Search
            scores, indices = self.index.search(query, min(top_k * 2, len(self.metadata)))
            
            # Apply filters and format results
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0 or idx >= len(self.metadata):
                    continue
                
                metadata = self.metadata[idx]
                
                # Apply filters
                if filters and not self._matches_filters(metadata, filters):
                    continue
                
                results.append({
                    'metadata': metadata,
                    'score': float(score),
                    'text': metadata.get('text', '')
                })
                
                if len(results) >= top_k:
                    break
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    def _matches_filters(self, metadata: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """Check if metadata matches filters."""
        for key, value in filters.items():
            if key not in metadata:
                return False
            
            metadata_value = metadata[key]
            
            if isinstance(value, str) and isinstance(metadata_value, str):
                if value.lower() not in metadata_value.lower():
                    return False
            elif metadata_value != value:
                return False
        
        return True
    
    async def save(self):
        """Save FAISS index and metadata to disk."""
        if not self.index:
            return
        
        try:
            # Save FAISS index
            faiss.write_index(self.index, str(self.index_path))
            
            # Save metadata
            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2, default=str)
            
            logger.info(f"Saved FAISS index with {len(self.metadata)} vectors")
            
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")
            raise
    
    async def get_count(self) -> int:
        """Get number of vectors in index."""
        return len(self.metadata) if self.metadata else 0

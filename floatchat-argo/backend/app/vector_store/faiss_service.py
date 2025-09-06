import os
import faiss
import json
import numpy as np
from typing import List, Dict, Any, Tuple, Optional

from sentence_transformers import SentenceTransformer


class FaissService:
    """
    Base FAISS service: handles vector storage & retrieval
    """

    def __init__(self, 
                 model_name: str = "sentence-transformers/all-MiniLM-L6-v2", 
                 index_path: str = "./data/vector/faiss_index"):
        self.model_name = model_name
        self.index_path = index_path
        os.makedirs(index_path, exist_ok=True)

        # Load HuggingFace embedding model
        self.embedding_model = SentenceTransformer(model_name)

        # FAISS index & metadata
        self.index: Optional[faiss.IndexFlatIP] = None
        self.id_to_meta: Dict[int, Dict[str, Any]] = {}
        self.next_id = 0

        # Try loading existing index
        self._load_index()

    def embed(self, texts: List[str]) -> np.ndarray:
        """
        Compute embeddings for a list of texts
        """
        return self.embedding_model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    def add_documents(self, docs: List[str], metadatas: List[Dict[str, Any]]):
        """
        Add documents with metadata to FAISS
        """
        if not self.index:
            dim = self.embedding_model.get_sentence_embedding_dimension()
            self.index = faiss.IndexFlatIP(dim)

        embeddings = self.embed(docs)

        self.index.add(embeddings)
        for i, meta in enumerate(metadatas):
            self.id_to_meta[self.next_id] = meta
            self.next_id += 1

        self._save_index()

    def search(self, query_embedding: List[float], top_k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        """
        Perform FAISS similarity search
        """
        if not self.index:
            raise ValueError("FAISS index is empty. Please add documents first.")

        query_vec = np.array([query_embedding]).astype("float32")
        scores, ids = self.index.search(query_vec, top_k)

        results = []
        for idx, score in zip(ids[0], scores[0]):
            if idx == -1:
                continue
            meta = self.id_to_meta.get(idx, {})
            results.append((meta, float(score)))

        return results

    def embed_query(self, query: str) -> np.ndarray:
        """
        Embed a query string into vector space
        """
        return self.embed([query])[0]

    def _save_index(self):
        """
        Save FAISS index & metadata
        """
        if self.index:
            faiss.write_index(self.index, os.path.join(self.index_path, "index.faiss"))
            with open(os.path.join(self.index_path, "metadata.json"), "w", encoding="utf-8") as f:
                json.dump(self.id_to_meta, f)

    def _load_index(self):
        """
        Load FAISS index & metadata if available
        """
        index_file = os.path.join(self.index_path, "index.faiss")
        meta_file = os.path.join(self.index_path, "metadata.json")

        if os.path.exists(index_file) and os.path.exists(meta_file):
            self.index = faiss.read_index(index_file)
            with open(meta_file, "r", encoding="utf-8") as f:
                self.id_to_meta = json.load(f)
            self.next_id = len(self.id_to_meta)
            print(f"✅ Loaded FAISS index with {self.next_id} documents")


# ============================================================
# ENHANCED VERSION with OCEANOGRAPHIC FILTERING
# ============================================================

class EnhancedFaissService(FaissService):
    """
    Enhanced FAISS service with domain-specific filtering for oceanographic data
    """

    def search_with_oceanographic_filters(self, 
                                          query_embedding: List[float], 
                                          filters: Dict[str, Any] = None,
                                          top_k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        """
        Enhanced search with oceanographic domain knowledge
        """
        initial_k = min(top_k * 3, 50)
        results = self.search(query_embedding, initial_k)

        if not filters:
            return results[:top_k]

        filtered_results = []

        for meta, score in results:
            include = True

            # Region filtering
            if "region" in filters:
                target_region = filters["region"].lower()
                meta_region = meta.get("region", "").lower()

                region_aliases = {
                    "arabian sea": ["arabian", "arab sea", "western indian ocean"],
                    "bay of bengal": ["bengal", "bay bengal", "eastern indian ocean"],
                    "indian ocean": ["indo", "tropical indian"]
                }

                match_found = False
                for region, aliases in region_aliases.items():
                    if target_region in aliases or target_region == region:
                        if meta_region in aliases or meta_region == region:
                            match_found = True
                            break

                if not match_found and target_region not in meta_region:
                    include = False

            # Parameter filtering
            if "parameters" in filters and include:
                required_params = filters["parameters"]
                if isinstance(required_params, str):
                    required_params = [required_params]

                content = meta.get("content", "").lower()
                param_found = any(param.lower() in content for param in required_params)
                if not param_found:
                    include = False

            # Temporal filtering
            if "year" in filters and include:
                target_year = filters["year"]
                meta_date = meta.get("date")
                if meta_date:
                    try:
                        if isinstance(meta_date, str):
                            meta_year = int(meta_date.split("-")[0])
                        else:
                            meta_year = meta_date.year
                        if abs(meta_year - target_year) > 1:
                            include = False
                    except:
                        pass

            # Float type filtering
            if "float_type" in filters and include:
                target_type = filters["float_type"].lower()
                meta_type = meta.get("float_type", "").lower()
                if target_type not in meta_type:
                    include = False

            # Quality filtering
            if "min_quality" in filters and include:
                min_quality = filters["min_quality"]
                meta_quality = meta.get("quality_score", 1.0)
                if meta_quality < min_quality:
                    include = False

            if include:
                filtered_results.append((meta, score))

            if len(filtered_results) >= top_k:
                break

        return filtered_results

    def get_regional_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about data coverage by region
        """
        stats = {
            "total_chunks": len(self.id_to_meta),
            "by_region": {},
            "by_parameter": {},
            "by_year": {}
        }

        for meta in self.id_to_meta.values():
            region = meta.get("region", "unknown")
            stats["by_region"][region] = stats["by_region"].get(region, 0) + 1

            content = meta.get("content", "").lower()
            for param in ["temperature", "salinity", "oxygen", "ph", "nitrate"]:
                if param in content:
                    stats["by_parameter"][param] = stats["by_parameter"].get(param, 0) + 1

            date = meta.get("date")
            if date:
                try:
                    year = date.year if hasattr(date, 'year') else int(str(date)[:4])
                    stats["by_year"][year] = stats["by_year"].get(year, 0) + 1
                except:
                    pass

        return stats

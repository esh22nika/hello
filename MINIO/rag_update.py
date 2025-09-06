# ==============================
# rag_update.py
# ==============================

import faiss
import numpy as np
from pymongo import MongoClient

mongo = MongoClient("mongodb://localhost:27017/")
db = mongo["floatchat"]
meta_col = db["metadata"]

dim = 768  # HuggingFace embedding dim
index = faiss.IndexFlatL2(dim)

docs = list(meta_col.find({}))
vectors = [np.array(d["embedding"], dtype="float32") for d in docs]
if vectors:
    index.add(np.stack(vectors))
    print(f"FAISS index updated with {len(vectors)} embeddings")

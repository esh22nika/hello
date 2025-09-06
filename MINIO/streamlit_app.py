# ==============================
# streamlit_app.py
# ==============================

import streamlit as st
import numpy as np
from rag_update import index, meta_col
from minio import Minio
from datetime import datetime

st.set_page_config(page_title="FloatChat AI")

st.title("FloatChat AI - Ocean Data Query")
query = st.text_input("Ask a question:")

if st.button("Search"):
    # Simple retrieval
    # Embed query
    from langchain.embeddings import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings()
    q_vec = embeddings.embed_query(query)
    
    D, I = index.search(np.array([q_vec], dtype="float32"), k=5)
    results = [meta_col.find()[i] for i in I[0]]
    
    for r in results:
        st.write(f"File: {r['file']}, Season: {r['season']}, Timestamp: {r['timestamp']}")

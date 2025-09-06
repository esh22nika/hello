# rag_index.py
from langchain.text_splitter import CharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.embeddings.huggingface import HuggingFaceEmbeddings
from minio_client import list_objects, download_object
from extract_nc import extract_nc_text
import os

DATA_DIR = "temp_data"
os.makedirs(DATA_DIR, exist_ok=True)

# ✅ Use HuggingFace embeddings
# You can replace 'sentence-transformers/all-MiniLM-L6-v2' with any HF model you like
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2",
                                   model_kwargs={"device": "cpu"})

def build_rag(bucket_name):
    docs = []
    for obj_name in list_objects(bucket_name):
        local_file = os.path.join(DATA_DIR, os.path.basename(obj_name))
        download_object(bucket_name, obj_name, local_file)
        text = extract_nc_text(local_file)
        docs.append(text)
    
    splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    texts = splitter.split_documents(docs)
    
    vector_store = FAISS.from_texts(texts, embeddings)
    return vector_store

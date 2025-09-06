# app.py
import streamlit as st
from rag_index import build_rag
from langchain.chains.question_answering import load_qa_chain
from langchain.llms import HuggingFacePipeline
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

st.title("🌊 Oceanographic RAG QA Dashboard (HuggingFace + Mistral)")

# Load model once
model_name = "mistralai/Mistral-7B-Instruct-v0"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)
pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=512,
    temperature=0.2
)
llm = HuggingFacePipeline(pipeline=pipe)

dataset_option = st.selectbox("Choose dataset", ["INCOIS", "Argo"])

if st.button("Load Dataset"):
    bucket = "incois-data" if dataset_option=="INCOIS" else "argo-data"
    st.info(f"Building RAG index for {bucket} ...")
    vector_store = build_rag(bucket)
    st.success("RAG index ready!")

query = st.text_input("Ask a question about ocean data:")

if st.button("Get Answer") and query:
    docs = vector_store.similarity_search(query, k=3)
    chain = load_qa_chain(llm, chain_type="stuff")
    answer = chain.run(input_documents=docs, question=query)
    st.write("**Answer:**", answer)

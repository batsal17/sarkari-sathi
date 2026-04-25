import os
import json
import pickle
import numpy as np
import faiss
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi
from langchain_huggingface import HuggingFaceEmbeddings
from src.generator.generator import rag_chat, clear_chat_history
from src.retriever.retriever import initialize_reranker
import torch

# ============================================
# STARTUP: Load all models once at server start
# ============================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(BASE_DIR, "../../.env"))

FAISS_STORE_DIR = os.path.join(BASE_DIR, "../embeddings/faiss_store")
FAISS_INDEX_PATH = os.path.join(FAISS_STORE_DIR, "faiss_index.bin")
CHUNKS_PATH = os.path.join(FAISS_STORE_DIR, "chunks.json")
BM25_CORPUS_PATH = os.path.join(FAISS_STORE_DIR, "bm25_corpus.pkl")

# Determine best available device
if torch.backends.mps.is_available():
    DEVICE = "mps"
elif torch.cuda.is_available():
    DEVICE = "cuda"
else:
    DEVICE = "cpu"

print("🚀 Initializing SarkariSathi API...")
print(f"📊 Device: {DEVICE}")

# 1. Load FAISS index
print("📌 Loading FAISS index...")
if not os.path.exists(FAISS_INDEX_PATH):
    raise FileNotFoundError(
        f"FAISS index not found at {FAISS_INDEX_PATH}. "
        "Please run ingest_script.py first to build the index."
    )
faiss_index = faiss.read_index(FAISS_INDEX_PATH)
print(f"✅ FAISS index loaded: {faiss_index.ntotal} vectors")

# 2. Load chunk store (text + metadata)
print("📄 Loading chunk store...")
with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
    all_chunks = json.load(f)
print(f"✅ Loaded {len(all_chunks)} chunks")

# 3. Load BM25 model
print("📝 Loading BM25 model...")
if not os.path.exists(BM25_CORPUS_PATH):
    raise FileNotFoundError(
        f"BM25 corpus not found at {BM25_CORPUS_PATH}. "
        "Please run ingest_script.py first."
    )
with open(BM25_CORPUS_PATH, "rb") as f:
    bm25_corpus = pickle.load(f)
bm25_model = BM25Okapi(bm25_corpus)
print("✅ BM25 model loaded")

# 4. Load Dense Embeddings
print("🔤 Loading dense embeddings...")
dense_embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": DEVICE},
    encode_kwargs={"normalize_embeddings": True}
)
print(f"✅ Dense embeddings loaded on {DEVICE}")

# 5. Pre-load Reranker
print("🔄 Pre-loading reranker model...")
initialize_reranker()
print("✅ All models loaded successfully!")

# ============================================
# FastAPI App
# ============================================

app = FastAPI(title="SarkariSathi Conversational API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request & Response Models
class ChatRequest(BaseModel):
    message: str

class SourceInfo(BaseModel):
    source_link: str
    source_type: str

class ChatResponse(BaseModel):
    reply: str
    sources: List[SourceInfo]

# Routes
@app.get("/")
def root():
    return {"message": "SarkariSathi API is running 🚀"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    query = req.message.strip()
    if not query:
        return {"reply": "कृपया प्रश्न लेख्नुहोस्।", "sources": []}

    try:
        result = rag_chat(
            faiss_index=faiss_index,
            query=query,
            dense_embeddings=dense_embeddings,
            bm25_model=bm25_model,
            all_chunks=all_chunks,
            alpha=0.5,
            n_retrieval=7,
            n_generation=3
        )

        if isinstance(result, str):
            return {"reply": result, "sources": []}

        return {
            "reply": result.get("answer", result.get("reply", "माफ गर्नुहोस्, केही समस्या आयो।")),
            "sources": result.get("sources", []),
        }

    except Exception as e:
        print("❌ Backend Error details:", e)
        return {"reply": f"त्रुटि: {str(e)}", "sources": []}

@app.post("/clear-history")
def clear_history():
    try:
        clear_chat_history()
        return {"message": "Chat history cleared successfully!"}
    except Exception as e:
        print("❌ Error clearing history:", e)
        return {"message": "⚠️ Error clearing history."}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "device": DEVICE,
        "gpu_available": DEVICE in ("cuda", "mps"),
        "faiss_vectors": faiss_index.ntotal,
        "chunks_loaded": len(all_chunks)
    }
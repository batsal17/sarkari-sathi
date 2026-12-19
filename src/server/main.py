import os
import re
import json
import time
import faiss
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from src.generator.generator import rag_chat, clear_chat_history
from src.retriever.retriever import initialize_reranker
import torch

# ============================================
# STARTUP: Load all models once at server start
# ============================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(BASE_DIR, "../../.env"))

# Groq model (overridable via GROQ_MODEL env var). Loaded after load_dotenv.
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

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

# 3. Build BM25 index from the chunk texts with the SAME tokenizer used for
# queries (words + character trigrams). Building it here (102 chunks, <1 s)
# guarantees corpus and query tokenization can never drift apart.
print("📝 Building BM25 index...")
from src.retriever.fast_path import build_bm25
try:
    from src.embeddings.utils import preprocess_text as _pre
except Exception:
    _pre = None
bm25_model = build_bm25(all_chunks, _pre)
print("✅ BM25 index built")

# 4. Load Dense Embeddings
print("🔤 Loading dense embeddings...")
dense_embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": DEVICE},
    encode_kwargs={"normalize_embeddings": True}
)
print(f"✅ Dense embeddings loaded on {DEVICE}")

# Warm-up: the first encode call is slow (kernel compilation / memory setup).
# Do it at startup so the first user does not pay for it.
dense_embeddings.embed_query("नागरिकता")

# 5. Pre-load Reranker (only when enabled; off by default to match the report)
from src.generator.generator import USE_RERANKER
if USE_RERANKER:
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
MAX_MESSAGE_LEN = 2000

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class SourceInfo(BaseModel):
    source_link: str
    source_type: str

class ChatResponse(BaseModel):
    reply: str
    sources: List[SourceInfo]

class ClearRequest(BaseModel):
    session_id: Optional[str] = None

class TranslateRequest(BaseModel):
    fields: Dict[str, str]

# Routes
@app.get("/")
def root():
    return {"message": "SarkariSathi API is running 🚀"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    query = req.message.strip()
    if not query:
        return {"reply": "कृपया प्रश्न लेख्नुहोस्।", "sources": []}
    query = query[:MAX_MESSAGE_LEN]
    session_id = (req.session_id or "default").strip() or "default"

    try:
        t0 = time.time()
        result = rag_chat(
            faiss_index=faiss_index,
            query=query,
            dense_embeddings=dense_embeddings,
            bm25_model=bm25_model,
            all_chunks=all_chunks,
            alpha=0.5,
            n_retrieval=7,
            n_generation=3,
            session_id=session_id,
        )

        if isinstance(result, str):
            return {"reply": result, "sources": []}

        print(f"⏱️ /chat answered in {time.time() - t0:.2f}s"
              f"{' (cache)' if result.get('cached') else ''}")
        return {
            "reply": result.get("answer", result.get("reply", "माफ गर्नुहोस्, केही समस्या आयो।")),
            "sources": result.get("sources", []),
        }

    except Exception as e:
        print("❌ Backend Error details:", e)
        return {"reply": f"त्रुटि: {str(e)}", "sources": []}

@app.post("/clear-history")
def clear_history(req: Optional[ClearRequest] = None):
    try:
        clear_chat_history(req.session_id if req else None)
        return {"message": "Chat history cleared successfully!"}
    except Exception as e:
        print("❌ Error clearing history:", e)
        return {"message": "⚠️ Error clearing history."}

@app.post("/translate")
def translate(req: TranslateRequest):
    """Transliterate/translate form field VALUES from Romanized English into
    Nepali (Devanagari). Used by the nibedan letter generators. On any failure
    the original values are returned so the frontend degrades gracefully."""
    fields = req.fields or {}
    if not fields:
        return {"fields": {}}
    try:
        llm = ChatGroq(model=GROQ_MODEL, temperature=0)
        prompt = (
            "You convert values for a Nepali government document into Nepali (Devanagari).\n"
            "For each key, transliterate personal names phonetically into Devanagari and use the "
            "standard Nepali form for place/office names.\n"
            "Return ONLY a JSON object with the EXACT same keys and Devanagari string values. "
            "No commentary, no extra keys.\n\n"
            f"{json.dumps(fields, ensure_ascii=False)}"
        )
        raw = llm.invoke(prompt).content
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        parsed = json.loads(match.group()) if match else {}
        # Only return the keys we were asked about; fall back to original per-key.
        out = {k: (str(parsed[k]) if isinstance(parsed.get(k), (str, int, float)) else v)
               for k, v in fields.items()}
        return {"fields": out}
    except Exception as e:
        print("❌ Translate error:", e)
        return {"fields": fields}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "device": DEVICE,
        "gpu_available": DEVICE in ("cuda", "mps"),
        "faiss_vectors": faiss_index.ntotal,
        "chunks_loaded": len(all_chunks)
    }
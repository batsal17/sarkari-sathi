import os
import sys
import json
import pickle
import importlib.util
import faiss
import torch
from rank_bm25 import BM25Okapi
from langchain_huggingface import HuggingFaceEmbeddings

# ==========================================
# 1. SETUP PATHS & FORCE IMPORT
# ==========================================
current_dir = os.getcwd()
sys.path.append(os.path.join(current_dir, "src"))

# Load retriever module explicitly to avoid folder/file conflicts
retriever_path = os.path.join(current_dir, "src", "retriever.py")
if not os.path.exists(retriever_path):
    retriever_path = os.path.join(current_dir, "src", "retriever", "retriever.py")

try:
    spec = importlib.util.spec_from_file_location("retriever_module", retriever_path)
    retriever_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retriever_module)
    print(f"✅ Successfully loaded retriever from: {retriever_path}")
except Exception as e:
    print(f"❌ Initialization Error: {e}")
    print(f"Path attempted: {retriever_path}")
    sys.exit(1)

# ==========================================
# 2. EXECUTION BLOCK
# ==========================================
if __name__ == "__main__":

    # --- Configuration ---
    FAISS_STORE_DIR = os.path.join(current_dir, "src", "embeddings", "faiss_store")
    FAISS_INDEX_PATH = os.path.join(FAISS_STORE_DIR, "faiss_index.bin")
    CHUNKS_PATH      = os.path.join(FAISS_STORE_DIR, "chunks.json")
    BM25_CORPUS_PATH = os.path.join(FAISS_STORE_DIR, "bm25_corpus.pkl")

    print("🔄 Loading FAISS index and models (this may take a minute)...")

    # --- Load FAISS index ---
    if not os.path.exists(FAISS_INDEX_PATH):
        print(f"❌ Error: FAISS index not found at {FAISS_INDEX_PATH}")
        print("   Run ingest_script.py first to build the index.")
        sys.exit(1)

    faiss_index = faiss.read_index(FAISS_INDEX_PATH)
    print(f"✅ FAISS index loaded: {faiss_index.ntotal} vectors")

    # --- Load chunk store ---
    if not os.path.exists(CHUNKS_PATH):
        print(f"❌ Error: chunks.json not found at {CHUNKS_PATH}")
        sys.exit(1)

    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        all_chunks = json.load(f)
    print(f"✅ Chunk store loaded: {len(all_chunks)} chunks")

    # --- Load BM25 model ---
    if not os.path.exists(BM25_CORPUS_PATH):
        print(f"❌ Error: bm25_corpus.pkl not found at {BM25_CORPUS_PATH}")
        sys.exit(1)

    with open(BM25_CORPUS_PATH, "rb") as f:
        bm25_corpus = pickle.load(f)
    bm25_model = BM25Okapi(bm25_corpus)
    print("✅ BM25 model loaded")

    # --- Load Dense Embeddings ---
    if torch.backends.mps.is_available():
        device = "mps"
    elif torch.cuda.is_available():
        device = "cuda"
    else:
        device = "cpu"

    print(f"🖥️  Using device: {device}")
    dense_embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": device},
        encode_kwargs={"normalize_embeddings": True}
    )
    print("✅ Dense embeddings loaded")

    # --- Test Query ---
    query    = "नागरिकता प्राप्त गर्न के के कागजात चाहिन्छ?"
    doc_type = "citizenship"

    print(f"\n🔍 Searching for: '{query}'")
    print(f"Filter: document_type='{doc_type}'")

    try:
        results = retriever_module.hybrid_search_faiss(
            faiss_index=faiss_index,
            all_chunks=all_chunks,
            bm25_model=bm25_model,
            query=query,
            dense_embeddings=dense_embeddings,
            doc_type=doc_type,
            alpha=0.5,
            top_k=3
        )

        if results:
            print(f"\n✨ SUCCESS! Found {len(results)} results:")
            for i, (text, score, metadata, chunk_id) in enumerate(results):
                print(f"\n--- Result {i+1} (Score: {score:.4f}) ---")
                print(f"ID: {chunk_id}")
                print(f"Content: {text[:300]}...")
        else:
            print("⚠️ No results returned. Check if your FAISS index has data.")

    except Exception as e:
        print(f"❌ Error during search: {e}")
        import traceback
        traceback.print_exc()
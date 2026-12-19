# %%
import json
import os
import sys
import numpy as np
import faiss
from typing import List
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from rank_bm25 import BM25Okapi
import torch
import pickle

# Make `from utils import ...` work no matter the current working directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import preprocess_text
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from src.retriever.fast_path import bm25_tokenize


# %%
def load_json_files(folder_path: str) -> List[Document]:
    all_docs = []
    chunk_counter = 1

    # Sorted so chunk IDs are the same on every machine and every rebuild.
    for filename in sorted(os.listdir(folder_path)):
        if not filename.endswith(".json"):
            continue

        file_path = os.path.join(folder_path, filename)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if "chunks" not in data:
                print(f"⚠️ {filename}: Missing 'chunks' key — skipped")
                continue

            for chunk in data["chunks"]:
                content = chunk.get("content", "").strip()
                metadata = {
                    "file": filename,
                    "chunk_id": str(chunk_counter),
                    "document_type": chunk.get("document_type", ""),
                    "section": chunk.get("section", ""),
                    "source_type": chunk.get("source_type", ""),
                    "source_link": chunk.get("source_link", ""),
                }

                # Flatten subsections, tags, refs
                for key in ["subsection", "tag", "references"]:
                    value = chunk.get(key, [])
                    if isinstance(value, list):
                        for i, v in enumerate(value):
                            metadata[f"{key}_{i+1}"] = str(v)
                    else:
                        metadata[f"{key}_1"] = str(value)

                all_docs.append(Document(page_content=content, metadata=metadata))
                chunk_counter += 1

        except Exception as e:
            print(f"❌ Error in {filename}: {e}")

    print(f"✅ Loaded {len(all_docs)} documents from {folder_path}")
    return all_docs


# %%
def build_faiss_index(
    documents: List[Document],
    dense_embeddings,
    output_dir: str = "faiss_store",
    batch_size: int = 32
):
    """
    Build and persist a local FAISS index + BM25 model from documents.

    Saves:
        - faiss_store/faiss_index.bin      → FAISS IndexFlatIP (normalized cosine)
        - faiss_store/chunks.json          → All chunk text + metadata for retrieval
        - faiss_store/bm25_corpus.pkl      → Tokenized BM25 corpus
        - faiss_store/bm25_params.json     → BM25 params (compatible with old interface)

    Args:
        documents: List of LangChain Document objects
        dense_embeddings: HuggingFace embeddings model
        output_dir: Directory to save all index files
        batch_size: Embedding batch size
    """
    os.makedirs(output_dir, exist_ok=True)

    total = len(documents)
    print(f"\n🚀 Building FAISS index for {total} documents...")

    # --- Step 1: Generate dense embeddings in batches ---
    all_vectors = []
    chunks_store = []

    for i in range(0, total, batch_size):
        batch = documents[i:i + batch_size]
        batch_no = i // batch_size + 1
        total_batches = (total + batch_size - 1) // batch_size
        print(f"➡️  Embedding batch {batch_no}/{total_batches} — {len(batch)} docs")

        texts = [doc.page_content for doc in batch]
        vectors = dense_embeddings.embed_documents(texts)

        for doc, vec in zip(batch, vectors):
            all_vectors.append(vec)
            chunks_store.append({
                "chunk_id": doc.metadata["chunk_id"],
                "text": doc.page_content,
                "metadata": doc.metadata
            })

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    # --- Step 2: Build FAISS IndexFlatIP with L2-normalized vectors (cosine similarity) ---
    print("\n📐 Building FAISS index...")
    vectors_np = np.array(all_vectors, dtype=np.float32)
    faiss.normalize_L2(vectors_np)  # Normalize for cosine similarity via inner product

    dimension = vectors_np.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(vectors_np)
    print(f"✅ FAISS index built: {index.ntotal} vectors of dimension {dimension}")

    # --- Step 3: Save FAISS index ---
    faiss_path = os.path.join(output_dir, "faiss_index.bin")
    faiss.write_index(index, faiss_path)
    print(f"💾 FAISS index saved to {faiss_path}")

    # --- Step 4: Save chunk store (text + metadata) ---
    chunks_path = os.path.join(output_dir, "chunks.json")
    with open(chunks_path, "w", encoding="utf-8") as f:
        json.dump(chunks_store, f, ensure_ascii=False, indent=2)
    print(f"💾 Chunk store saved to {chunks_path}")

    # --- Step 5: Fit and save BM25 model ---
    print("\n📝 Fitting BM25 model...")
    tokenized_corpus = []
    for doc in documents:
        # Same tokenizer as the server and the query side (words + char trigrams).
        tokenized_corpus.append(bm25_tokenize(doc.page_content, preprocess_text))

    bm25_model = BM25Okapi(tokenized_corpus)

    # Save tokenized corpus for BM25 reconstruction on load
    bm25_corpus_path = os.path.join(output_dir, "bm25_corpus.pkl")
    with open(bm25_corpus_path, "wb") as f:
        pickle.dump(tokenized_corpus, f)
    print(f"💾 BM25 corpus saved to {bm25_corpus_path}")

    print(f"\n🎉 FAISS store complete! All files in '{output_dir}/'")
    print(f"   - faiss_index.bin  ({index.ntotal} vectors, dim={dimension})")
    print(f"   - chunks.json      ({len(chunks_store)} chunks)")
    print(f"   - bm25_corpus.pkl  ({len(tokenized_corpus)} docs)")

    return index, chunks_store, bm25_model


# %%
# ---- Run ingestion ----

# Absolute paths anchored to this file, so it works from any working directory
# and writes to the store the server actually loads (src/embeddings/faiss_store).
_BASE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(_BASE, "..", "..", "data", "processed")
OUTPUT_DIR = os.path.join(_BASE, "faiss_store")


def main():
    # Determine device (MPS for Apple Silicon, CUDA for NVIDIA, else CPU)
    if torch.backends.mps.is_available():
        device = "mps"
    elif torch.cuda.is_available():
        device = "cuda"
    else:
        device = "cpu"

    print(f"Using device: {device}")

    print("Loading documents...")
    docs = load_json_files(DATA_PATH)

    print("Loading dense embedding model...")
    dense_embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": device},
        encode_kwargs={"normalize_embeddings": True}
    )

    print("\n🚀 Starting FAISS index build...")
    build_faiss_index(
        documents=docs,
        dense_embeddings=dense_embeddings,
        output_dir=OUTPUT_DIR,
        batch_size=32
    )

    print("\n🏁 Ingestion complete!")
    print(f"Run your server — it will load from '{OUTPUT_DIR}/' at startup.")


if __name__ == "__main__":
    main()
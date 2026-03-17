import os
import sys
import importlib.util
import torch

# ==========================================
# 1. SETUP PATHS & FORCE IMPORT
# ==========================================
current_dir = os.getcwd()
sys.path.append(os.path.join(current_dir, "src"))

# We explicitly point to the file to avoid the "Folder vs File" conflict
# Checking the most likely location based on your project structure
retriever_path = os.path.join(current_dir, "src", "retriever.py")

# If the file is actually inside a subfolder called 'retriever'
if not os.path.exists(retriever_path):
    retriever_path = os.path.join(current_dir, "src", "retriever", "retriever.py")

try:
    spec = importlib.util.spec_from_file_location("retriever_module", retriever_path)
    retriever_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retriever_module)
    
    # Standard Imports
    from pinecone import Pinecone
    from pinecone_text.sparse import BM25Encoder
    from langchain_huggingface import HuggingFaceEmbeddings
    from embeddings.utils import preprocess_text
    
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
    # Using your provided key and index name
    PINECONE_API_KEY = "pcsk_3pvNna_L47ZvPXPf5ibLzF9iSJCMoA1Lsdqgypb3bYKvMrMVsea8EdkwBF3oALKqV4hbdd"
    INDEX_NAME = "nepali-docs-hybrid"
    
    print("🔄 Initializing Pinecone and Models (this may take a minute)...")
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(INDEX_NAME)

    # Load Dense Embeddings (Nepali Model)
    dense_embeddings = HuggingFaceEmbeddings(
        model_name="universalml/Nepali_Embedding_Model"
    )

    # Load Sparse Encoder (BM25)
    # Ensure bm25_params.json is in your root folder
    if os.path.exists("bm25_params.json"):
        bm25_encoder = BM25Encoder().load("bm25_params.json")
        print("✅ BM25 Encoder loaded")
    else:
        print("❌ Error: 'bm25_params.json' not found in root directory.")
        sys.exit(1)

    # --- Test Query ---
    # Natural Nepali query for citizenship
    query = "नागरिकता प्राप्त गर्न के के कागजात चाहिन्छ?"
    doc_type = "citizenship"
    tag = "eligibility & requirements"
    
    print(f"\n🔍 Searching for: '{query}'")
    print(f"Filter: {doc_type} | {tag}")

    try:
        # Call the hybrid_search function from your loaded retriever file
        results = retriever_module.hybrid_search(
            index=index,
            query=query,
            dense_embeddings=dense_embeddings,
            bm25_encoder=bm25_encoder,
            doc_type=doc_type,
            tag=tag,
            alpha=0.5, # 50/50 balance between Keyword and Semantic
            top_k=3
        )

        if results:
            print(f"\n✨ SUCCESS! Found {len(results)} results:")
            for i, (text, score, metadata, chunk_id) in enumerate(results):
                print(f"\n--- Result {i+1} (Score: {score:.4f}) ---")
                print(f"ID: {chunk_id}")
                print(f"Content: {text[:300]}...")
        else:
            print("⚠️ No results returned. Check if your Pinecone index actually has data.")

    except Exception as e:
        print(f"❌ Error during search: {e}")
        import traceback
        traceback.print_exc()
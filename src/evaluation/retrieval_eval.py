"""Retrieval-only evaluation (no LLM calls, no API keys needed).

Measures Recall@k and MRR of the retrieval stage on the labelled questions in
data/qa/, using stable chunk keys ("<file>#<position>"). By default it scores
BM25 only, which needs no model download. Pass --dense to include the BGE-M3
dense model and the full hybrid fusion used by the server.

Usage (from the repository root):
    python -m src.evaluation.retrieval_eval            # BM25 only
    python -m src.evaluation.retrieval_eval --dense    # BM25 + dense hybrid
"""

import argparse
import json
import os
from collections import defaultdict

from src.retriever.fast_path import bm25_tokenize, build_bm25, classify_doc_type

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
STORE = os.path.join(ROOT, "src", "embeddings", "faiss_store")
QA_FILES = ["citizenship_qa", "passport_qa", "test_mixed_qa"]

try:
    from src.embeddings.utils import preprocess_text
except Exception:
    preprocess_text = None


def chunk_keys(chunks):
    """Stable key for each chunk: '<source file>#<position within that file>'."""
    seen = defaultdict(int)
    keys = []
    for c in chunks:
        f = c.get("metadata", {}).get("file", "")
        seen[f] += 1
        keys.append(f"{f}#{seen[f]}")
    return keys


def load_questions():
    out = []
    for name in QA_FILES:
        path = os.path.join(ROOT, "data", "qa", f"{name}.json")
        with open(path, encoding="utf-8") as f:
            for q in json.load(f):
                out.append((name, q["question"], set(q["relevant_chunk_keys"])))
    return out


def evaluate(score_fn, chunks, keys, questions, ks=(3, 7)):
    doc_types = [c.get("metadata", {}).get("document_type", "") for c in chunks]
    totals = {k: 0.0 for k in ks}
    mrr = 0.0
    for _, question, relevant in questions:
        dt, _ = classify_doc_type(question)
        idx = [i for i in range(len(chunks)) if not dt or doc_types[i] == dt] or list(range(len(chunks)))
        scores = score_fn(question, idx)
        ranked = [keys[i] for i in sorted(idx, key=lambda i: -scores[i])]
        for k in ks:
            totals[k] += len(relevant & set(ranked[:k])) / len(relevant)
        mrr += next((1 / (r + 1) for r, key in enumerate(ranked) if key in relevant), 0.0)
    n = len(questions)
    return {**{f"recall@{k}": 100 * v / n for k, v in totals.items()}, "mrr": mrr / n, "n": n}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dense", action="store_true", help="include BGE-M3 dense + hybrid fusion")
    ap.add_argument("--alpha", type=float, default=0.5)
    args = ap.parse_args()

    with open(os.path.join(STORE, "chunks.json"), encoding="utf-8") as f:
        chunks = json.load(f)
    keys = chunk_keys(chunks)
    questions = load_questions()
    splits = {
        "dev": [q for q in questions if q[0] != "test_mixed_qa"],
        "test": [q for q in questions if q[0] == "test_mixed_qa"],
    }

    bm25 = build_bm25(chunks, preprocess_text)
    bm25_cache = {}

    def bm25_scores(question):
        if question not in bm25_cache:
            raw = bm25.get_scores(bm25_tokenize(question, preprocess_text))
            top = max(raw) if max(raw) > 0 else 1.0
            bm25_cache[question] = raw / top
        return bm25_cache[question]

    systems = {"BM25": lambda q, idx: bm25_scores(q)}

    if args.dense:
        import numpy as np
        from langchain_huggingface import HuggingFaceEmbeddings
        emb = HuggingFaceEmbeddings(model_name="BAAI/bge-m3", encode_kwargs={"normalize_embeddings": True})
        doc_vecs = np.array(emb.embed_documents([c["text"] for c in chunks]), dtype=np.float32)

        def dense(q, idx):
            qv = np.array(emb.embed_query(q), dtype=np.float32)
            return doc_vecs @ qv

        def hybrid(q, idx):
            d = dense(q, idx)
            sub = d[idx]
            lo, hi = float(sub.min()), float(sub.max())
            d_norm = (d - lo) / (hi - lo if hi > lo else 1.0)
            return args.alpha * d_norm + (1 - args.alpha) * bm25_scores(q)

        systems["Dense"] = dense
        systems[f"Hybrid (alpha={args.alpha})"] = hybrid

    print(f"{'System':24s} {'Split':5s} {'N':>3s} {'R@3':>6s} {'R@7':>6s} {'MRR':>6s}")
    for name, fn in systems.items():
        for split, qs in splits.items():
            r = evaluate(fn, chunks, keys, qs)
            print(f"{name:24s} {split:5s} {r['n']:3d} {r['recall@3']:6.1f} {r['recall@7']:6.1f} {r['mrr']:6.3f}")


if __name__ == "__main__":
    main()

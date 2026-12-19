"""End-to-end evaluation of the running pipeline.

Runs every question in data/qa/ through the same code path as the /chat
endpoint, scores answers with an LLM judge at temperature 0 (deterministic,
unlike the earlier notebook runs at 0.5), scores retrieval with stable chunk
keys, and records the response time of each question.

Requires GROQ_API_KEY, and GOOGLE_API_KEY for the default Gemini judge
(use --judge groq to judge with the Groq model instead).

Usage (from the repository root):
    python -m src.evaluation.run_eval --name optimized
Results are written to src/evaluation_results/<name>/.
"""

import argparse
import json
import os
import re
import statistics
import time

os.environ.setdefault("ANSWER_CACHE_TTL", "0")  # measure real latency, not cache hits

from src.evaluation.retrieval_eval import ROOT, chunk_keys  # noqa: E402

JUDGE_PROMPT = """You are an expert evaluator for a question-answering system about Nepali government documents.
Compare the generated answer with the ground truth answer and output a score from 0 to 1.
1.0: all key information present and accurate. 0.8-0.9: minor omissions. 0.6-0.7: main points covered, some details missing.
0.4-0.5: partial. 0.2-0.3: very limited. 0.0-0.1: wrong or no useful information.
Compare meaning, not wording; the language of the answer does not matter.

Ground truth answer:
{gt}

Generated answer:
{gen}

Output ONLY a single number between 0.0 and 1.0."""


def make_judge(kind):
    if kind == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    else:
        from langchain_groq import ChatGroq
        llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)

    def judge(gt, gen):
        text = llm.invoke(JUDGE_PROMPT.format(gt=gt, gen=gen)).content
        m = re.findall(r"[01](?:\.\d+)?|\.\d+", text)
        return max(0.0, min(1.0, float(m[0]))) if m else 0.0
    return judge


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="optimized")
    ap.add_argument("--judge", choices=["gemini", "groq"], default="gemini")
    args = ap.parse_args()

    from src.server import main as srv  # loads index, BM25, embeddings once
    from src.generator.generator import rag_chat, clear_chat_history

    keys = chunk_keys(srv.all_chunks)
    id_to_key = {str(c.get("chunk_id", i + 1)): keys[i] for i, c in enumerate(srv.all_chunks)}
    judge = make_judge(args.judge)
    out_dir = os.path.join(ROOT, "src", "evaluation_results", args.name)
    os.makedirs(out_dir, exist_ok=True)

    for name in ["citizenship_qa", "passport_qa", "test_mixed_qa"]:
        with open(os.path.join(ROOT, "data", "qa", f"{name}.json"), encoding="utf-8") as f:
            questions = json.load(f)
        rows = []
        for q in questions:
            clear_chat_history("eval")
            t0 = time.time()
            res = rag_chat(srv.faiss_index, q["question"], srv.dense_embeddings, srv.bm25_model,
                           srv.all_chunks, session_id="eval")
            elapsed = time.time() - t0
            retrieved = [id_to_key.get(str(i), "") for i in res.get("retrieved_chunk_ids", [])][:7]
            relevant = set(q["relevant_chunk_keys"])
            tp = len(relevant & set(retrieved))
            precision = tp / len(retrieved) if retrieved else 0.0
            recall = tp / len(relevant) if relevant else 0.0
            f1 = 2 * precision * recall / (precision + recall) if tp else 0.0
            score = judge(q["answer"], res.get("answer", ""))
            rows.append({
                "question": q["question"], "ground_truth_answer": q["answer"],
                "generated_answer": res.get("answer", ""), "retrieved_chunk_keys": retrieved,
                "relevant_chunk_keys": sorted(relevant), "response_time_sec": round(elapsed, 3),
                "sources": res.get("sources", []), "answer_score": score,
                "precision": precision, "recall": recall, "f1": f1,
            })
            print(f"{score:.2f}  R@7={recall:.2f}  {elapsed:5.2f}s  {q['question'][:60]}")
        with open(os.path.join(out_dir, f"eval_{name}.json"), "w", encoding="utf-8") as f:
            json.dump({"document_type": name, "detailed_results": rows}, f, ensure_ascii=False, indent=2)
        print(f"== {name}: answer {100 * statistics.mean(r['answer_score'] for r in rows):.1f}%  "
              f"recall@7 {100 * statistics.mean(r['recall'] for r in rows):.1f}%  "
              f"median time {statistics.median(r['response_time_sec'] for r in rows):.2f}s")


if __name__ == "__main__":
    main()

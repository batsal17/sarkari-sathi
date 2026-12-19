# SarkariSathi (सरकारी साथी)

An AI-powered assistant helping Nepali citizens navigate government
document procedures with ease.

SarkariSathi is a bilingual chatbot that simplifies the complex process of
obtaining government documents like citizenship certificates and
passports. Built using Retrieval-Augmented Generation (RAG), it provides
accurate, step-by-step guidance sourced directly from verified official
documents.

## 🚀 Why SarkariSathi?

Navigating government procedures in Nepal can be confusing and
time-consuming. SarkariSathi addresses this by:

-   Providing clear, conversational guidance in both Nepali and English
-   Delivering verified information from official government sources
-   Offering instant answers without searching through multiple
    documents
-   Citing sources for transparency and trust

## ✨ Features

-   🌐 *Bilingual Support* -- Seamlessly handles queries in Nepali and
    English
-   🔍 *Hybrid Search* -- Combines semantic understanding with keyword
    matching
-   📚 *Source Citations* -- Answers always reference official
    documents
-   💬 *Context-Aware* -- Maintains conversational flow
-   ✅ *Verified Information* -- Based on acts, rules, FAQs,
    guidelines

## 🛠️ Tech Stack

### *Backend*

-   FastAPI
-   FAISS (local vector store)
-   Groq API (LLM inference)
-   LangChain + LangGraph

### *Embedding & Retrieval*

-   Embedding model: BAAI/bge-m3 (1024-d dense)
-   Hybrid retrieval: dense (FAISS) + BM25, α = 0.5, filtered by the
    query's document type; the rewritten and the original query are both
    searched and merged; top-7 retrieved, top-3 passed to generation
-   Reranker: jinaai/jina-reranker-v2-base-multilingual (evaluated; it did
    not improve answer quality, so it is **off by default**; enable with
    `USE_RERANKER=1`)
-   LLM (Groq): Llama-3.3-70B in the evaluated system. Groq has since
    retired that model, so the code now defaults to `openai/gpt-oss-120b`
    (override with `GROQ_MODEL`)
-   Chunking: Gemini 2.5 Flash, section-aware (see
    `src/preprocessing/chunking.ipynb`), with Preeti→Unicode conversion

### *Frontend*

-   Next.js
-   Tailwind CSS

## 📁 Project Structure

    sarkari-sathi/
    ├── data/                    # Raw data, processed chunks, QA pairs
    ├── frontend/                # Next.js application
    ├── src/
    │   ├── embeddings/          # Vector generation
    │   ├── generator/           # Response generation
    │   ├── preprocessing/       # Document chunking
    │   ├── retriever/           # Search strategies
    │   ├── server/              # FastAPI backend
    │   └── qa_test.ipynb        # Evaluation pipeline
    └── README.md

## ⚙️ Getting Started

### *Prerequisites*

-   Node.js 18+
-   Python 3.12 (the pinned dependency set was verified against it)
-   A Groq API key — get one at https://console.groq.com

## 🧩 Installation

Clone the repository:

```bash
git clone git@github.com:batsal17/sarkari-sathi.git
cd sarkari-sathi
```

Create a virtual environment and install backend dependencies:

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

### *Configure environment variables*

Create a `.env` file in the repository root containing your Groq key:

```
GROQ_API_KEY=your_groq_key_here
```

Optional settings: `QUERY_MODEL`, `REASONING_EFFORT`, `GEN_TEMPERATURE`,
`ANSWER_CACHE_TTL`, `USE_RERANKER`. Optionally add `GROQ_MODEL` to override the default
(`openai/gpt-oss-120b`).

`.env` is gitignored — never commit a real key.

## ▶️ Running the App

### *Start the backend*

Run from the **repository root** — the server is imported as a package,
so running it from inside `src/server/` will fail with an `ImportError`:

```bash
source venv/bin/activate
uvicorn src.server.main:app --reload
```

API available at: *http://127.0.0.1:8000* — check
*http://127.0.0.1:8000/health* to confirm the index loaded.

On first run the embedding and reranker models are downloaded from
Hugging Face, so the first request takes noticeably longer than
subsequent ones.

### *Start the frontend*

```bash
cd frontend
npm run dev
```

Web app available at: *http://localhost:3000*

The frontend talks to `http://127.0.0.1:8000` by default; override it by
setting `NEXT_PUBLIC_API_URL`.

### *Rebuilding the index (optional)*

A prebuilt FAISS index ships in `src/embeddings/faiss_store/`, so the
server runs without any ingestion step. Rebuild it only after adding or
changing source documents:

```bash
python -m src.embeddings.ingest_script
```

## 📚 Dataset

The shipped index (`src/embeddings/faiss_store/`) contains **102 chunks**:

| Source | Document type | Chunks |
|---|---|---|
| Citizenship Act | citizenship | 30 |
| Citizenship process documents | citizenship | 14 |
| Citizenship FAQs (MoHA) | citizenship | 9 |
| Passport guide & FAQs | passport | 49 |

Birth-registration chunks (17) are prepared in `data/processed/` and are
included when the index is rebuilt with `python -m src.embeddings.ingest_script`.

Each chunk carries metadata (document type, section, tags, cross-references,
source link) used for filtering and citations.

## 📊 Evaluation

The full project report is in [`docs/SarkariSathi_Final_Report.pdf`](docs/SarkariSathi_Final_Report.pdf).
All numbers below are recomputed from the per-question results by
`python -m src.evaluation.summarize_results`; see
[`src/evaluation_results/RESULTS.md`](src/evaluation_results/RESULTS.md).

-   **Questions:** 28 development (18 citizenship, 10 passport) and 15
    held-out test questions, all in Nepali, in `data/qa/`
-   **Answer score:** each answer rated 0–1 against a reference answer by an
    LLM judge (Gemini 2.5 Flash)
-   **Recall@7 / Precision@7:** against manually labelled relevant chunks

Development set (top-7 retrieval, top-3 to generation):

| Configuration | α | Reranker | Answer score | Recall@7 |
|---|---|---|---|---|
| Dense only | 1.0 | No | 78.9% | 89.9% |
| Hybrid | 0.75 | No | 84.1% | 90.2% |
| **Hybrid (default)** | **0.5** | **No** | **87.1%** | **90.2%** |
| Hybrid + Jina | 0.75 | Yes | 83.4% | 88.5% |
| Hybrid + Jina | 0.5 | Yes | 85.0% | 90.2% |

Held-out test set (α = 0.5 with reranker): **89.3%** answer score,
**88.9%** Recall@7.

Main findings: hybrid search clearly beats dense-only retrieval, mostly on
passport questions (73.0% → 87–88%), and document-type filtering plus top-7
retrieval gave the largest gains during development. The reranker did not
help. Because the LLM judge runs at temperature 0.5, differences of 1–3
points between configurations are within run-to-run noise.

After the evaluation, the retrieval stack was moved to GPU (MPS) and a
local FAISS index, bringing warm-run response time to about 1.2 s.

## ⚡ Speed & Accuracy Optimizations

Changes made after the evaluation above, aimed at accurate, consistent answers
in less time:

| Change | Effect |
|---|---|
| BM25 uses the same tokenizer for corpus and queries (words + character trigrams) | Nepali suffix variants (नागरिकता / नागरिकताको / नागरिकतामा) now match. BM25 Recall@3: 55.4% → 70.3% (dev), 51.1% → 67.8% (test); MRR 0.63 → 0.80 (dev) |
| Deterministic language detection and keyword document-type classification | First-turn Nepali questions skip the query-processing LLM call (42 of 43 evaluation questions, 0 misclassified) |
| Cross-referenced sub-sections extracted with rules instead of an LLM call per reference | Removes up to several LLM calls per question |
| Faster model for query processing (`QUERY_MODEL`, default `openai/gpt-oss-20b`) | Used only for English and follow-up questions |
| Generation at temperature 0, low reasoning effort (`REASONING_EFFORT`) | Same question → same answer; shorter generation time |
| Answer cache for first-turn questions (`ANSWER_CACHE_TTL`, default 6 h) | Repeated questions are answered instantly and identically |
| Query-embedding cache, model warm-up at startup, reused LLM client | No cold-start penalty for the first user |
| Stricter prompt: copy fees, dates and numbers exactly; answer first; say when the answer is not in the documents | Fewer paraphrased or invented figures |
| Stable, sorted chunk IDs and stable evaluation labels (`relevant_chunk_keys`) | Evaluations score correctly on any index rebuild |

LLM calls per question: first-turn Nepali 2+N → 1; repeated question → 0.

Measure it yourself:

```bash
python -m src.evaluation.retrieval_eval          # retrieval only, no API keys
python -m src.evaluation.retrieval_eval --dense  # include BGE-M3 hybrid
python -m src.evaluation.run_eval --name optimized   # end-to-end, needs GROQ_API_KEY + GOOGLE_API_KEY
python -m pytest tests                           # unit tests
```

## ⚠️ Current Scope & Limitations

-   Indexed documents cover citizenship and passport; birth registration is
    prepared but not in the shipped index
-   Evaluation questions are in Nepali; English queries (translated to
    Nepali before retrieval) are not formally evaluated
-   Small evaluation set (28 + 15 questions) and an LLM judge rather than
    human raters

## 🛣️ Roadmap

-   [ ] Add more government document categories
-   [ ] Improve translation quality
-   [ ] Support mixed-language documents
-   [ ] Large-scale user testing
-   [ ] Mobile application

## 👥 Team

Built by:
*Birat Thapa* *Batsal Bhusal*
------------------------------------------------------------------------

Note: Set up environment variables for API keys and database credentials
before running the application.

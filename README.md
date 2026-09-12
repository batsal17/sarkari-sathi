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

-   Embedding Model: BAAI/bge-m3 (1024d)
-   Hybrid retrieval: Dense vectors + BM25 sparse search
-   Reranker: jinaai/jina-reranker-v2-base-multilingual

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

Optionally add `GROQ_MODEL` to override the default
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

Knowledge base consists of official Nepali government documents
regarding:

-   Citizenship acts & regulations
-   Passport rules & guidelines
-   Government FAQs
-   Procedural guides & forms

Documents are chunked with metadata (type, section, tags, source links)
for precise retrieval.

### *Evaluation Data*

-   28 QA pairs for evaluation
-   15 QA pairs for testing
-   Manually labeled chunks as ground truth

## 📊 Performance

Our best configuration:

-   *85.77% / 89.3%* Answer Correctness (eval/test)
-   *90.23% / 88.9%* Recall@7
-   Uses hybrid search (50-50 dense/sparse split) with document-type
    filtering + reranking

Tested on *43* real-world citizenship/passport queries.

## ⚠️ Current Scope & Limitations

-   Supports only citizenship and passport procedures
-   Optimized for Nepali retrieval; English translation may vary
-   Evaluation dataset is relatively small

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

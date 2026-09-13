import time
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_classic.output_parsers import StructuredOutputParser, ResponseSchema
import re
import os
import numpy as np
import faiss
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
from src.embeddings.utils import tokenize_for_bm25

# NOTE: The original compiled module hard-coded a Groq API key on this line.
# It has been removed for security. Provide GROQ_API_KEY via the environment
# (src/server/main.py loads it from .env). Rotate the previously leaked key.
# os.environ["GROQ_API_KEY"] = "<removed – set in .env>"

# Groq chat model. The original 'llama-3.3-70b-versatile' was decommissioned by
# Groq; default to a currently-available model. Override via the GROQ_MODEL env var.
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

reranker_model = None
reranker_tokenizer = None

# Tokens of (query + chunk) the reranker actually reads. Chunks are mean 159 /
# median 130 / p90 264 tokens, so the old hardcoded 128 truncated 61% of chunks
# and hid 40% of the corpus text from the model that decides relevance.
# Measured R@3 over data/qa/ reranking the hybrid top-7 (alpha=0.6). The ms
# column is from a back-to-back sweep and runs hot -- use it for the ordering,
# not the absolute cost; in the real pipeline on an idle host, 7 pairs at 256
# costs ~2.2s.
#     no reranker     68.2%
#     max_length=128  72.1%   <- old value: real cost for only +3.9pp, a bad trade
#     max_length=256  84.5%   <- best quality per second
#     max_length=512  87.6%
# Raise to 512 if answer quality matters more than latency; lower only if you
# have measured that you can afford to.
RERANK_MAX_LENGTH = int(os.getenv("RERANK_MAX_LENGTH", "256"))

# How many hybrid-search candidates get reranked.
RERANK_POOL = int(os.getenv("RERANK_POOL", "7"))
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


def initialize_reranker():
    global reranker_model, reranker_tokenizer
    if reranker_model is None:
        print("Loading reranker model...")
        reranker_tokenizer = AutoTokenizer.from_pretrained("jinaai/jina-reranker-v2-base-multilingual")
        # The checkpoint declares bfloat16. On CPU that is emulated unless the
        # host has AMX/avx512_bf16, which makes reranking ~6x slower than fp32
        # (measured: 10.1s vs 1.7s for 10 pairs on a Haswell i7). Use fp32 on
        # CPU and keep the checkpoint dtype on GPU, where bf16 is a real win.
        reranker_dtype = "auto" if device.type == "cuda" else torch.float32
        reranker_model = AutoModelForSequenceClassification.from_pretrained(
            "jinaai/jina-reranker-v2-base-multilingual",
            torch_dtype=reranker_dtype,
            trust_remote_code=True,
        )
        reranker_model.to(device)
        reranker_model.eval()
        print("Reranker model loaded successfully")


_rerank_cache = {}


def rerank_chunks(query, chunks, top_k=None):
    cache_key = query + str([c[3] for c in chunks])
    if cache_key in _rerank_cache:
        print("Reranker cache hit!")
        return _rerank_cache[cache_key]

    if not chunks:
        return (chunks, [])

    if reranker_model is None:
        initialize_reranker()

    print(f"Reranking {len(chunks)} chunks...")
    pairs = [[query, chunk[0]] for chunk in chunks]

    with torch.no_grad():
        inputs = reranker_tokenizer(pairs, padding=True, truncation=True, return_tensors="pt",
                                    max_length=RERANK_MAX_LENGTH)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        scores = reranker_model(**inputs, return_dict=True).logits.view(-1).float()

    reranked = []
    for i, chunk in enumerate(chunks):
        text, original_score, metadata, chunk_id = chunk
        reranked.append((text, scores[i].item(), metadata, chunk_id, i))

    reranked.sort(key=lambda x: x[1], reverse=True)
    print("Reranking complete!")

    final_chunks = [(c[0], c[1], c[2], c[3]) for c in reranked]
    if top_k:
        final_chunks = final_chunks[:top_k]

    _rerank_cache[cache_key] = (final_chunks, [c[3] for c in final_chunks])
    return (final_chunks, [c[3] for c in final_chunks])


def LLM(prompt, temperature):
    llm = ChatGroq(model=GROQ_MODEL, temperature=temperature)
    return prompt | llm


def to_nepali_numeral(number):
    # Fix: original bytecode mapped ASCII->ASCII (a no-op). Map to Devanagari digits.
    return str(number).translate(str.maketrans('0123456789', '०१२३४५६७८९'))


def process_query_unified(query, chat_history=''):
    response_schemas = [
        ResponseSchema(name='original_query', description='The original user query as provided'),
        ResponseSchema(name='language', description="Either 'english' or 'nepali'"),
        ResponseSchema(name='translated_query', description='Nepali translation if English, else empty'),
        ResponseSchema(name='rewritten_query', description='Standalone Nepali query for vector search'),
        ResponseSchema(name='document_type', description="One of 'passport', 'citizenship', or 'birth_registration'"),
        ResponseSchema(name='tag', description='One of the relevant category tags'),
    ]
    parser = StructuredOutputParser.from_response_schemas(response_schemas)
    history_section = f"**Previous Conversation:**\n{chat_history}\n\n---\n" if chat_history and chat_history.strip() else ''
    prompt_text = (
        'You are an assistant for Nepali government document Q&A.\n\n'
        + history_section
        + 'Detect language, translate to Nepali if English, rewrite as standalone Nepali query, '
        + 'categorize into document_type (passport/citizenship/birth_registration) and tag.\n\n'
        + 'Use birth_registration for questions about registering a birth/death/marriage/divorce, '
        + 'birth certificates (जन्म दर्ता), or the local registrar.\n'
        + 'Citizenship tags: eligibility & requirements, procedure, recommendation, legal, special case, correction & modification\n'
        + 'Passport tags: eligibility & requirements, procedure, special case, correction & modification, legal\n'
        + 'Birth registration tags: eligibility & requirements, procedure, correction & modification, legal, fees\n'
        + "Fee queries use 'procedure' tag.\n\n"
        + parser.get_format_instructions()
        + '\n\nUSER QUERY: ' + query
        + '\n\nOUTPUT (JSON only):'
    )
    llm = ChatGroq(model=GROQ_MODEL, temperature=0.0)
    response = llm.invoke(prompt_text)

    try:
        parsed = parser.parse(response.content)
        print(f"Language: {parsed['language']}, Doc Type: {parsed['document_type']}")
        return {
            'original_query': parsed['original_query'],
            'language': parsed.get('language', 'nepali'),
            'translated_query': parsed.get('translated_query', ''),
            'rewritten_query': parsed['rewritten_query'],
            'document_type': parsed['document_type'],
            'tag': parsed['tag'],
        }
    except Exception as e:
        print(f"Error parsing: {e}")
        return None


def hybrid_search_faiss(faiss_index, all_chunks, bm25_model, query, dense_embeddings, doc_type, alpha=0.6, top_k=7):
    try:
        dense_vector = np.array(dense_embeddings.embed_query(query), dtype=np.float32).reshape(1, -1)
        faiss.normalize_L2(dense_vector)

        filtered_indices = [
            i for i, c in enumerate(all_chunks)
            if c.get('metadata', {}).get('document_type', '') == doc_type
        ]
        if not filtered_indices:
            filtered_indices = list(range(len(all_chunks)))

        filtered_chunks = [all_chunks[i] for i in filtered_indices]

        n_search = min(len(all_chunks), max(top_k * 5, 50))
        distances, faiss_ids = faiss_index.search(dense_vector, n_search)

        # Set, not list: this membership test runs once per FAISS hit, and
        # `filtered_indices` is up to len(all_chunks) long.
        filtered_set = set(filtered_indices)
        dense_scores = {
            int(fid): float(dist)
            for dist, fid in zip(distances[0], faiss_ids[0])
            if int(fid) in filtered_set
        }

        # Must be the SAME tokenizer that built bm25_corpus.pkl (see
        # src/embeddings/utils.tokenize_for_bm25), or the query is scored
        # against a vocabulary it can never match.
        tokenized_query = tokenize_for_bm25(query)
        bm25_scores_raw = bm25_model.get_scores(tokenized_query)
        max_bm25 = max(bm25_scores_raw) if max(bm25_scores_raw) > 0 else 1.0
        bm25_scores_norm = bm25_scores_raw / max_bm25

        all_dense_vals = list(dense_scores.values())
        max_dense = max(all_dense_vals) if all_dense_vals else 1.0
        min_dense = min(all_dense_vals) if all_dense_vals else 0.0
        dense_range = (max_dense - min_dense) if max_dense != min_dense else 1.0

        combined = []
        for local_idx, global_idx in enumerate(filtered_indices):
            d_score = dense_scores.get(global_idx, 0.0)
            d_norm = (d_score - min_dense) / dense_range
            # bm25_scores_norm is indexed by position in `all_chunks` (the BM25
            # corpus covers every chunk), so it must be read with global_idx.
            # Reading it with local_idx attached each filtered chunk the score of
            # a *different* chunk whenever a doc_type filter was applied — with a
            # 'passport' filter all 49 passport chunks got a foreign BM25 score.
            b_norm = float(bm25_scores_norm[global_idx])
            score = alpha * d_norm + (1 - alpha) * b_norm
            chunk = filtered_chunks[local_idx]
            combined.append((
                chunk.get('text', ''),
                score,
                chunk.get('metadata', {}),
                chunk.get('chunk_id', str(global_idx)),
            ))

        combined.sort(key=lambda x: x[1], reverse=True)
        print(f"Retrieved {len(combined[:top_k])} chunks from hybrid search")
        return combined[:top_k]
    except Exception:
        import traceback
        traceback.print_exc()
        return []


def fetch_reference_chunks_faiss(all_chunks, filename, section, doc_type):
    try:
        return [
            (c.get('text', ''), c.get('metadata', {}))
            for c in all_chunks
            if c.get('metadata', {}).get('file') == filename
            and c.get('metadata', {}).get('section') == section
            and c.get('metadata', {}).get('document_type') == doc_type
        ][:10]
    except Exception as e:
        print(f"Error fetching reference chunks: {e}")
        return []


def extract_subsections_with_llm(chunk_content, section, subsections):
    subs_text = ', '.join(subsections)
    prompt_text = (
        f"तपाईं नेपाली कानूनी कागजातमा विशेषज्ञ हुनुहुन्छ।\n\n"
        f"तल दिइएको दफा {section} को उपदफा धेरै उपदफा समावेश छ:\n\n{{text}}\n\n"
        f"कृपया सिर्फ उपदफा ({subs_text}) को सामग्री मात्र निकाल्नुहोस्।"
    )
    prompt = PromptTemplate(input_variables=['text'], template=prompt_text)
    response = LLM(prompt, 0.0).invoke({'text': chunk_content})
    return [s.strip() for s in response.content.strip().split('\n') if s.strip()]


def retriever(faiss_index, query, dense_embeddings, bm25_model, all_chunks,
              chat_history='', n_retrieval=7, n_generation=3, alpha=0.6, use_reranker=True):
    try:
        t0 = time.time()
        processed = process_query_unified(query, chat_history)
        print(f"Query processing: {time.time() - t0:.3f}s")
        # Non-fatal classification: if the classifier LLM fails, fall back to the
        # raw query with no doc_type filter instead of failing the whole request.
        if processed:
            rewritten_query = processed.get('rewritten_query') or query
            doc_type = processed.get('document_type', '') or ''
        else:
            processed = {'language': 'nepali', 'document_type': '', 'rewritten_query': query}
            rewritten_query = query
            doc_type = ''

        t1 = time.time()
        # Build a candidate pool from BOTH the rewritten and the ORIGINAL query so
        # retrieval survives the rewriter drifting in meaning (e.g. "fee" -> "documents").
        # Both are filtered by the classified doc_type to avoid cross-domain leakage.
        # (If classification failed, doc_type is '' so these become unfiltered.)
        # Merge + dedup by chunk_id (keep the higher hybrid score).
        pool = {}
        searches = [(rewritten_query, doc_type), (query, doc_type)]
        for qq, dt in searches:
            if not qq:
                continue
            for r in hybrid_search_faiss(faiss_index, all_chunks, bm25_model, qq,
                                         dense_embeddings, dt, alpha, n_retrieval):
                cid = r[3]
                if cid not in pool or r[1] > pool[cid][1]:
                    pool[cid] = r
        search_results = sorted(pool.values(), key=lambda x: x[1], reverse=True)
        print(f"Hybrid search: {time.time() - t1:.3f}s ({len(search_results)} candidates)")

        if not search_results:
            return (f"No relevant chunks found for '{doc_type}'.", processed, [], [])

        all_original_chunks = search_results.copy()
        top_score = search_results[0][1] if search_results else 0
        # Rerank the FULL candidate pool (capped for latency), not just the top 3 —
        # otherwise a strong-but-lower-ranked chunk can never reach generation.
        # Rerank against the ORIGINAL user query (what they actually asked).
        chunks_for_reranking = search_results[:RERANK_POOL]

        # No confidence gate. There used to be `top_score < 0.85` here, on the
        # theory that a high hybrid score means the reranker has nothing to add.
        # Measured over data/qa/, that is false — the reranker helps by the same
        # amount on both sides of any cutoff, so the gate only ever skipped work
        # that was worth doing:
        #     score >= 0.85 (n=32)  skipping cost 20.8pp R@3
        #     score <  0.85 (n=11)  reranking gained 24.2pp R@3
        # A top1-vs-top2 margin gate was tested too and is worse still. Every
        # threshold tried scored below always-reranking, so the reranker now
        # always runs; set use_reranker=False to turn it off deliberately.
        should_rerank = use_reranker
        print(f"Top score: {top_score:.4f} — Reranking: {should_rerank} "
              f"(pool={len(chunks_for_reranking)}, max_length={RERANK_MAX_LENGTH})")

        if should_rerank:
            t2 = time.time()
            reranked_results, _ = rerank_chunks(query, chunks_for_reranking)
            print(f"Reranking: {time.time() - t2:.3f}s")
            generation_results = reranked_results[:n_generation]
            reranked_chunks_for_generation = reranked_results
        else:
            print("Skipping reranker — disabled via use_reranker=False")
            generation_results = search_results[:n_generation]
            reranked_chunks_for_generation = search_results

        final_context_with_sources = []
        for content, score, metadata, chunk_id in generation_results:
            if not isinstance(metadata, dict):
                metadata = {}

            chunk_refs = []
            refs = [v for k, v in metadata.items() if k.startswith('references_') and v]
            filename = metadata.get('file')

            for ref in refs:
                match = re.match(r'(\d+)(?:\((\d+)\))?', ref)
                if not match:
                    continue
                ref_section, ref_sub = match.groups()
                try:
                    ref_chunks = fetch_reference_chunks_faiss(all_chunks, filename, ref_section, doc_type)
                    for ref_content, ref_meta in ref_chunks:
                        subsections = [v for k, v in ref_meta.items() if k.startswith('subsection_') and v]
                        if ref_sub is None:
                            chunk_refs.append(f"{to_nepali_numeral(ref_section)}: {ref_content}")
                        elif ref_sub in subsections:
                            extracted = extract_subsections_with_llm(ref_content, ref_section, [ref_sub])
                            chunk_refs.append(f"{to_nepali_numeral(ref_section)}({to_nepali_numeral(ref_sub)}): {extracted[0]}")
                except Exception as e:
                    print(f"Error fetching reference: {e}")

            context_text = ''
            if chunk_refs:
                context_text += 'Reference Chunks:\n' + '\n'.join(chunk_refs) + '\n'
            context_text += 'Base Chunk:\n' + content
            context_text += f"\n\nSource Link: {metadata.get('source_link', '')}\nSource Type: {metadata.get('source_type', '')}"

            final_context_with_sources.append({
                'context': context_text.strip(),
                'source_link': metadata.get('source_link', ''),
                'source_type': metadata.get('source_type', ''),
                'chunk_id': chunk_id,
                'score': score,
            })

        return (final_context_with_sources, processed, all_original_chunks, reranked_chunks_for_generation)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return (f"Error: {e}", None, [], [])

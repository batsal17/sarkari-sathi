import os
import json
import re
from typing import List, Dict, TypedDict, Tuple, Annotated
import operator
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from src.retriever.retriever import retriever
from src.retriever.fast_path import TTLCache, normalize_query

# NOTE: The original compiled module hard-coded a Groq API key on this line.
# It has been removed for security. Provide GROQ_API_KEY via the environment
# (src/server/main.py loads it from .env). Rotate the previously leaked key.
# os.environ["GROQ_API_KEY"] = "<removed – set in .env>"

DEFAULT_N_RETRIEVAL = 7
DEFAULT_N_GENERATION = 3
DEFAULT_ALPHA = 0.5
# Jina reranker was evaluated (report Config C) but is off in production for latency.
# Set USE_RERANKER=1 to enable it.
USE_RERANKER = os.getenv("USE_RERANKER", "0").lower() in ("1", "true", "yes")

# Groq chat model. The original 'llama-3.3-70b-versatile' was decommissioned by
# Groq; default to a currently-available model. Override via the GROQ_MODEL env var.
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
# Reasoning effort for gpt-oss models ("low" | "medium" | "high"). "low" keeps
# latency down; the task is extracting answers from given context, which needs
# little reasoning. Ignored by models that do not support it.
REASONING_EFFORT = os.getenv("REASONING_EFFORT", "low")
# Temperature 0 so the same question always gets the same answer.
GEN_TEMPERATURE = float(os.getenv("GEN_TEMPERATURE", "0"))

# Cache of complete answers for first-turn questions (no chat history).
# Same question -> same answer instantly. Set ANSWER_CACHE_TTL=0 to disable.
_ANSWER_CACHE_TTL = float(os.getenv("ANSWER_CACHE_TTL", str(6 * 3600)))
_answer_cache = TTLCache(maxsize=1024, ttl=_ANSWER_CACHE_TTL)

_llm_client = None


def _get_llm():
    """Create the generation client once and reuse it (keeps the HTTP connection warm)."""
    global _llm_client
    if _llm_client is None:
        kwargs = dict(model=GROQ_MODEL, temperature=GEN_TEMPERATURE)
        if 'gpt-oss' in GROQ_MODEL and REASONING_EFFORT:
            kwargs['reasoning_effort'] = REASONING_EFFORT
        try:
            _llm_client = ChatGroq(**kwargs)
        except Exception:
            kwargs.pop('reasoning_effort', None)
            _llm_client = ChatGroq(**kwargs)
    return _llm_client


class ChatState(TypedDict):
    query: str
    context: List[Dict]
    chat_history: Annotated[List[BaseMessage], operator.add]
    response_language: str
    answer: str
    sources: List[Dict]
    error: str
    retrieved_chunk_ids: List[str]
    reranked_chunk_ids: List[str]
    all_retrieved_chunks: List[Tuple]
    reranked_chunks: List[Tuple]


# Per-session chat history: {session_id: [BaseMessage, ...]}.
# Was a single module-global list shared across ALL users; now isolated per session.
_chat_histories: Dict[str, List[BaseMessage]] = {}
_rag_app = None


def _get_current_history(session_id: str):
    return _chat_histories.get(session_id, [])[-12:]


def _update_global_history(session_id: str, new_messages):
    _chat_histories.setdefault(session_id, []).extend(new_messages)


def _format_input(query, context_list, chat_history, response_language):
    history_str = ''
    for msg in chat_history:
        role = 'User' if isinstance(msg, HumanMessage) else 'Assistant'
        history_str += role + ': ' + msg.content + '\n'
    history_section = 'Previous Conversation:\n' + history_str.strip() + '\n---\n' if history_str.strip() else ''
    lang = 'CRITICAL: Respond in English.' if response_language == 'english' else 'CRITICAL: Respond in Nepali.'
    contexts = ''
    for idx, ctx in enumerate(context_list, 1):
        text = ctx.get('context', '') if isinstance(ctx, dict) else str(ctx)
        contexts += 'Context ' + str(idx) + ':\n' + text + '\n'
    prompt = 'You are SarkariSathi, an assistant for Nepali government procedures.\n\n'
    prompt += history_section + '\n'
    prompt += lang + '\n\n'
    prompt += (
        'Rules:\n'
        '1. Answer ONLY from the context below. Never use outside knowledge.\n'
        '2. If the context does not contain the answer, reply exactly: यस बारेमा मलाई जानकारी छैन।\n'
        '3. Copy fees, amounts, deadlines, ages, section numbers, office names and document names '
        'exactly as written in the context. Do not round or paraphrase numbers.\n'
        '4. Be concise: give the direct answer first, then the required documents or steps as a short list if relevant.\n'
        '5. If the answer depends on the applicant\'s situation, state each case separately.\n\n'
    )
    prompt += 'Context:\n' + contexts + '\n'
    prompt += 'Question: ' + query + '\n\n'
    prompt += ('Respond ONLY with JSON: {"answer": "your answer", "source_indices": [numbers of the '
               'contexts you used]}')
    return prompt


def _retrieve_node(state, faiss_index, dense_embeddings, bm25_model, all_chunks, alpha, n_retrieval, n_generation):
    try:
        query = state['query']
        chat_history = state['chat_history']
        history_str = ''
        for m in chat_history:
            role = 'User' if isinstance(m, HumanMessage) else 'Assistant'
            history_str += role + ': ' + m.content + '\n'

        result = retriever(
            faiss_index=faiss_index,
            query=query,
            dense_embeddings=dense_embeddings,
            bm25_model=bm25_model,
            all_chunks=all_chunks,
            chat_history=history_str,
            n_retrieval=n_retrieval,
            n_generation=n_generation,
            alpha=alpha,
            use_reranker=USE_RERANKER,
        )

        # retriever() returns a 4-tuple; on failure the first element is an error
        # string (e.g. "Error: ...", "No relevant chunks found ...") rather than a
        # list of context dicts. Detect that so the error surfaces cleanly instead
        # of being unpacked and iterated character-by-character into the prompt.
        if isinstance(result, str):
            error_msg = result
        elif isinstance(result, (tuple, list)) and result and isinstance(result[0], str):
            error_msg = result[0]
        else:
            error_msg = None

        if error_msg is not None:
            return {
                'error': error_msg,
                'context': [],
                'retrieved_chunk_ids': [],
                'reranked_chunk_ids': [],
                'all_retrieved_chunks': [],
                'reranked_chunks': [],
            }

        context_list, processed_info, all_original_chunks, reranked_chunks = result
        lang = processed_info.get('language', 'nepali') if processed_info else 'nepali'
        return {
            'context': context_list,
            'response_language': lang,
            'error': '',
            'retrieved_chunk_ids': [c[3] for c in all_original_chunks if len(c) > 3],
            'reranked_chunk_ids': [c[3] for c in reranked_chunks if len(c) > 3],
            'all_retrieved_chunks': all_original_chunks,
            'reranked_chunks': reranked_chunks,
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            'error': str(e),
            'context': [],
            'retrieved_chunk_ids': [],
            'reranked_chunk_ids': [],
            'all_retrieved_chunks': [],
            'reranked_chunks': [],
        }


# Answer returned by the model when the context does not contain the answer.
# Must match the fallback string instructed in _format_input.
_NOT_FOUND_MARKER = 'यस बारेमा मलाई जानकारी छैन'


def _src_from_ctx(ctx):
    """Extract a {source_link, source_type} dict from a context chunk, or None."""
    if not isinstance(ctx, dict):
        return None
    src = {
        'source_link': ctx.get('source_link', ''),
        'source_type': ctx.get('source_type', ''),
    }
    if not (src['source_link'] or src['source_type']):
        return None
    return src


def _dedup_sources(srcs):
    out, seen = [], set()
    for src in srcs:
        if src is None:
            continue
        key = (src['source_link'], src['source_type'])
        if key not in seen:
            seen.add(key)
            out.append(src)
    return out


def _build_sources(source_indices, context):
    """Build cited sources, grounded in the actually-retrieved context chunks.

    Prefer the indices the model reports it used; if it reports none/invalid ones,
    fall back to citing every retrieved chunk so a real answer is never left
    uncited. All returned sources are guaranteed to come from `context` — the
    model cannot invent a citation.
    """
    picked = []
    for idx in source_indices or []:
        if isinstance(idx, str) and idx.strip().isdigit():
            idx = int(idx.strip())
        if not isinstance(idx, int):
            continue
        if 1 <= idx <= len(context):
            picked.append(_src_from_ctx(context[idx - 1]))
    picked = _dedup_sources(picked)
    if picked:
        return picked
    # Fallback: cite all retrieved chunks (grounded, never hallucinated).
    return _dedup_sources(_src_from_ctx(c) for c in context)


def _generate_node(state):
    try:
        if state.get('error'):
            return {'answer': state['error'], 'sources': [], 'chat_history': []}

        raw_text = _get_llm().invoke(
            _format_input(state['query'], state['context'], state['chat_history'], state['response_language'])
        ).content
        clean_answer = raw_text.strip()
        source_indices = []

        try:
            match = re.search('{.*}', raw_text, re.DOTALL)
            if match:
                parsed = json.loads(match.group())
                clean_answer = parsed.get('answer', '').strip() or raw_text.strip()
                source_indices = parsed.get('source_indices', [])
        except Exception:
            pass

        # Ground citations in the retrieved context; suppress them when the model
        # says it couldn't find the answer (don't cite sources for a non-answer).
        if _NOT_FOUND_MARKER in clean_answer:
            sources = []
        else:
            sources = _build_sources(source_indices, state['context'])

        return {
            'answer': clean_answer,
            'sources': sources,
            'error': '',
            'chat_history': [
                HumanMessage(content=state['query']),
                AIMessage(content=clean_answer),
            ],
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'answer': 'Error: ' + str(e), 'sources': [], 'error': str(e), 'chat_history': []}


def _build_rag_graph(faiss_index, dense_embeddings, bm25_model, all_chunks, alpha, n_retrieval, n_generation):
    workflow = StateGraph(ChatState)
    workflow.add_node(
        'retrieve',
        lambda state: _retrieve_node(
            state, faiss_index, dense_embeddings, bm25_model, all_chunks, alpha, n_retrieval, n_generation
        ),
    )
    workflow.add_node('generate', _generate_node)
    workflow.set_entry_point('retrieve')
    workflow.add_edge('retrieve', 'generate')
    workflow.add_edge('generate', END)
    return workflow.compile()


def rag_chat(faiss_index, query, dense_embeddings, bm25_model, all_chunks,
             alpha=DEFAULT_ALPHA, n_retrieval=DEFAULT_N_RETRIEVAL, n_generation=DEFAULT_N_GENERATION,
             session_id="default"):
    global _rag_app
    history = _get_current_history(session_id)
    cache_key = None
    if not history and _ANSWER_CACHE_TTL > 0:
        cache_key = (GROQ_MODEL, normalize_query(query))
        cached = _answer_cache.get(cache_key)
        if cached is not None:
            _update_global_history(session_id, [HumanMessage(content=query), AIMessage(content=cached['answer'])])
            return dict(cached, cached=True)
    if _rag_app is None:
        _rag_app = _build_rag_graph(faiss_index, dense_embeddings, bm25_model, all_chunks, alpha, n_retrieval, n_generation)

    initial_state = ChatState(
        query=query,
        context=[],
        chat_history=_get_current_history(session_id),
        response_language='nepali',
        answer='',
        sources=[],
        error='',
        retrieved_chunk_ids=[],
        reranked_chunk_ids=[],
        all_retrieved_chunks=[],
        reranked_chunks=[],
    )

    try:
        final_state = _rag_app.invoke(initial_state)
        new_msgs = final_state.get('chat_history', [])
        if len(new_msgs) == len(initial_state['chat_history']) + 2:
            _update_global_history(session_id, new_msgs[-2:])
        result = {
            'answer': final_state.get('answer', 'An unknown error occurred.'),
            'sources': final_state.get('sources', []),
            'retrieved_chunk_ids': final_state.get('retrieved_chunk_ids', []),
            'reranked_chunk_ids': final_state.get('reranked_chunk_ids', []),
        }
        # Only cache successful answers.
        if cache_key is not None and not final_state.get('error') and not result['answer'].startswith('Error'):
            _answer_cache.set(cache_key, result)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'answer': 'Error: ' + str(e), 'sources': []}


def clear_chat_history(session_id=None):
    """Clear one session's history, or all sessions when session_id is None."""
    if session_id is None:
        _chat_histories.clear()
        _answer_cache.clear()
    else:
        _chat_histories.pop(session_id, None)
    print(f'Chat history cleared! (session={session_id or "ALL"})')

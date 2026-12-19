"""Lightweight helpers for fast, consistent retrieval.

Everything here is deterministic and runs without network calls, so it can
replace LLM calls on the hot path and be unit-tested in isolation.
"""

import re
import time
import threading
from collections import OrderedDict

DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_PUNCT = re.compile(r"[\u0964\u0965?!,.:;()\[\]{}\"“”‘’'*\-–—/|]+")


# --------------------------------------------------------------------------
# Language detection
# --------------------------------------------------------------------------
def detect_language(text: str, threshold: float = 0.2) -> str:
    """'nepali' if more than `threshold` of letters are Devanagari, else 'english'."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "nepali"
    share = sum(1 for c in letters if DEVANAGARI.match(c)) / len(letters)
    return "nepali" if share > threshold else "english"


# --------------------------------------------------------------------------
# Document-type classification (keyword rules, no LLM)
# --------------------------------------------------------------------------
_DOC_KEYWORDS = {
    "passport": [
        "राहदानी", "पासपोर्ट", "passport", "epassport", "e-passport", "mrp",
        "travel document", "यात्रा अनुमति",
    ],
    "citizenship": [
        "नागरिकता", "citizenship", "वंशज", "अंगीकृत", "naturali",
    ],
    "birth_registration": [
        "जन्म दर्ता", "जन्मदर्ता", "मृत्यु दर्ता", "विवाह दर्ता", "सम्बन्ध विच्छेद",
        "बसाइँसराइ दर्ता", "पञ्जिकाधिकारी", "birth registration", "birth certificate",
        "death registration", "marriage registration", "vital registration",
    ],
}


def classify_doc_type(text: str):
    """Return (doc_type, confident). Confident only if exactly one type matches."""
    t = text.lower()
    hits = {dt: sum(t.count(k) for k in kws) for dt, kws in _DOC_KEYWORDS.items()}
    matched = [dt for dt, n in hits.items() if n > 0]
    if len(matched) == 1:
        return matched[0], True
    if matched:
        best = max(matched, key=lambda d: hits[d])
        return best, False
    return "", False


# --------------------------------------------------------------------------
# BM25 tokenization
# --------------------------------------------------------------------------
def _base_tokens(text: str, preprocess=None):
    if preprocess is not None:
        try:
            text = preprocess(text)
        except Exception:
            pass
    text = _PUNCT.sub(" ", text.lower())
    return [w for w in text.split() if len(w) > 1]


def bm25_tokenize(text: str, preprocess=None, ngram: int = 3):
    """Words plus character n-grams of each word.

    Nepali attaches case markers and suffixes to words (नागरिकता, नागरिकताको,
    नागरिकतामा). Character trigrams let BM25 match these variants. The same
    function MUST be used for the corpus and for queries.
    """
    out = []
    for w in _base_tokens(text, preprocess):
        out.append(w)
        padded = f"#{w}#"
        if len(padded) <= ngram:
            out.append(padded)
        else:
            out.extend(padded[i:i + ngram] for i in range(len(padded) - ngram + 1))
    return out


def build_bm25(chunks, preprocess=None):
    """Build a BM25 index over chunk texts with the shared tokenizer."""
    from rank_bm25 import BM25Okapi
    corpus = [bm25_tokenize(c.get("text", ""), preprocess) for c in chunks]
    return BM25Okapi(corpus)


def needs_llm_processing(query: str, chat_history: str = ""):
    """Decide whether the LLM query-processing call can be skipped.

    It is skipped for a first-turn Nepali question whose document type is
    clear from keywords. Follow-ups (need rewriting), English questions (need
    translation for BM25) and ambiguous ones still go to the LLM.
    """
    if chat_history and chat_history.strip():
        return True
    if detect_language(query) != "nepali":
        return True
    _, confident = classify_doc_type(query)
    return not confident


# --------------------------------------------------------------------------
# Small thread-safe LRU cache with TTL
# --------------------------------------------------------------------------
class TTLCache:
    def __init__(self, maxsize: int = 512, ttl: float = 6 * 3600):
        self.maxsize, self.ttl = maxsize, ttl
        self._data = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None
            value, ts = item
            if time.time() - ts > self.ttl:
                del self._data[key]
                return None
            self._data.move_to_end(key)
            return value

    def set(self, key, value):
        with self._lock:
            self._data[key] = (value, time.time())
            self._data.move_to_end(key)
            while len(self._data) > self.maxsize:
                self._data.popitem(last=False)

    def clear(self):
        with self._lock:
            self._data.clear()


MAX_REF_CHARS = 1200


def extract_subsection(chunk_content: str, subsection) -> str:
    """Return the text of sub-section (n) from a section chunk without an LLM call.

    Sub-sections in the Acts are written as "(१) ...", "(२) ...". The text runs
    until the next sub-section number (n+1), so cross-references such as
    "उपदफा (१)" inside the text do not cut it short. If the sub-section cannot
    be located, the (truncated) section text is returned.
    """
    to_dev = str.maketrans("0123456789", "०१२३४५६७८९")
    to_ascii = str.maketrans("०१२३४५६७८९", "0123456789")
    try:
        n = int(str(subsection).translate(to_ascii))
    except ValueError:
        return chunk_content.strip()[:MAX_REF_CHARS]
    cur = re.escape("(" + str(n).translate(to_dev) + ")")
    nxt = re.escape("(" + str(n + 1).translate(to_dev) + ")")
    m = re.search(cur + r"(.*?)(?=" + nxt + r"|$)", chunk_content, re.DOTALL)
    text = m.group(0).strip() if m else chunk_content.strip()
    return text[:MAX_REF_CHARS]


def normalize_query(q: str) -> str:
    return " ".join(_PUNCT.sub(" ", q.lower()).split())

from nepalikit.tokenization import Tokenizer
from nepalikit.preprocessing import TextProcessor
from nepalikit.manage_stopwords import load_stopwords, remove_stopwords_from_text
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, "stopwords")

processor = TextProcessor()
tokenizer = Tokenizer()
stopwords = load_stopwords(file_path)

def preprocess_text(text:str):
    clean_text = processor.remove_html_tags(text)
    clean_text = processor.remove_special_characters(clean_text)
    clean_text = remove_stopwords_from_text(clean_text,stopwords)
    tokens = tokenizer.tokenize(clean_text, level='word')
    tokens = [t for t in tokens if t not in stopwords and len(t) > 1]
    return tokenizer.detokenize(tokens)

# --- BM25 tokenization -------------------------------------------------------
# The BM25 corpus and the search-time query MUST be tokenized by the same
# function, or scores are computed against a vocabulary the query can never hit.
# `preprocess_text` above is unsuitable for this: remove_special_characters()
# strips every Latin character and Arabic digit, so it deletes English terms
# ("MRP", "e-Passport", "Certificate"), URLs and fee amounts ("रु. 5000" -> "रु").
# On this bilingual corpus that silently removed Latin text from 17 of 102
# chunks. tokenize_for_bm25 keeps Devanagari, Latin and digits, and is the one
# tokenizer used by both src/embeddings/ingest_script.py and
# src/retriever/retriever.py.

import re as _re

# Devanagari block + Latin letters + digits; everything else is a separator, so
# "e-Passport" -> ["e", "passport"] and a URL splits into its label parts.
# U+0964/U+0965 (danda "।" and double danda "॥") are punctuation that lives
# INSIDE the Devanagari block, so they are excluded explicitly -- otherwise
# "हो।" survives as its own token while the bare stopword "हो" is dropped,
# which is exactly the corpus/query mismatch this function exists to prevent.
# Devanagari digits (U+0966-U+096F) are kept.
_BM25_TOKEN = _re.compile(r"[0-9A-Za-z\u0900-\u0963\u0966-\u097f]+")


def tokenize_for_bm25(text: str):
    """Tokenize Nepali/English text for BM25. Returns a list of tokens."""
    if not text:
        return []
    tokens = _BM25_TOKEN.findall(text.lower())
    return [t for t in tokens if len(t) > 1 and t not in stopwords]

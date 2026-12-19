"""Unit tests for the deterministic fast-path helpers (no models, no API keys).

Run from the repository root:  python -m pytest tests
"""

import json
import os
import time

import pytest

from src.retriever.fast_path import (
    TTLCache,
    bm25_tokenize,
    build_bm25,
    classify_doc_type,
    detect_language,
    extract_subsection,
    needs_llm_processing,
    normalize_query,
)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


# ---------------------------------------------------------------- language
@pytest.mark.parametrize("text,lang", [
    ("नागरिकता कसरी लिने?", "nepali"),
    ("How do I renew my passport?", "english"),
    ("MRP बाट ePassport अनिवार्य कहिले हुन्छ?", "nepali"),
    ("", "nepali"),
])
def test_detect_language(text, lang):
    assert detect_language(text) == lang


# ---------------------------------------------------------------- doc type
@pytest.mark.parametrize("text,expected", [
    ("राहदानी बनाउन कसरी आवेदन दिने?", "passport"),
    ("How do I get a passport?", "passport"),
    ("वंशजको आधारमा नागरिकता लिन के चाहिन्छ?", "citizenship"),
    ("जन्म दर्ता कति दिनभित्र गर्नुपर्छ?", "birth_registration"),
])
def test_classify_doc_type_confident(text, expected):
    assert classify_doc_type(text) == (expected, True)


def test_classify_doc_type_unknown():
    assert classify_doc_type("अनलाइन फाराम भरिसकेपछि के गर्नुपर्छ?") == ("", False)


def test_classify_doc_type_on_labelled_questions():
    """Never confidently wrong on the evaluation questions."""
    wrong = []
    for name, expected in [("citizenship_qa", "citizenship"), ("passport_qa", "passport")]:
        with open(os.path.join(ROOT, "data", "qa", f"{name}.json"), encoding="utf-8") as f:
            for q in json.load(f):
                pred, confident = classify_doc_type(q["question"])
                if confident and pred != expected:
                    wrong.append(q["question"])
    assert wrong == []


# ---------------------------------------------------------------- LLM skip
def test_needs_llm_processing():
    assert not needs_llm_processing("राहदानी बनाउन कसरी आवेदन दिने?")
    assert needs_llm_processing("How do I get a passport?")            # needs translation
    assert needs_llm_processing("यसको शुल्क कति हो?", "User: राहदानी")  # follow-up
    assert needs_llm_processing("अनलाइन फाराम भरिसकेपछि के गर्नुपर्छ?")  # ambiguous type


# ---------------------------------------------------------------- BM25
def test_bm25_tokenize_matches_suffix_variants():
    a = set(bm25_tokenize("नागरिकता"))
    b = set(bm25_tokenize("नागरिकताको"))
    shared = a & b
    assert len(shared) >= 3  # shared character trigrams despite the suffix


def test_bm25_tokenize_strips_punctuation():
    toks = bm25_tokenize("शुल्क कति हो?")
    assert "हो?" not in toks and all("?" not in t for t in toks)


def test_bm25_same_tokenizer_ranks_relevant_first():
    chunks = [
        {"text": "राहदानीको शुल्क पाँच हजार रुपैयाँ हुन्छ ।"},
        {"text": "वंशजको नाताले नागरिकता प्राप्त गर्न निवेदन दिनुपर्छ ।"},
        {"text": "जन्म दर्ता पैंतीस दिनभित्र गर्नुपर्छ ।"},
        {"text": "अंगीकृत नागरिकताका लागि गृह मन्त्रालयमा निवेदन दिनुपर्छ ।"},
        {"text": "विवाह दर्ता वडा कार्यालयमा गरिन्छ ।"},
    ]
    bm25 = build_bm25(chunks)
    scores = bm25.get_scores(bm25_tokenize("राहदानीमा कति शुल्क लाग्छ?"))
    assert scores[0] > scores[1]


# ---------------------------------------------------------------- subsections
ACT = ("३. वंशजको नाताले नेपाली नागरिकता प्राप्ति : (१) बाबु वा आमा नेपालको नागरिक "
       "रहेछ भने नागरिक हुनेछ ।(२) उपदफा (१) मा जुनसुकै कुरा लेखिएको भएतापनि दफा ५ "
       "बमोजिम हुनेछ ।(३) यो तेस्रो उपदफा हो ।")


def test_extract_subsection_ignores_inner_reference():
    text = extract_subsection(ACT, 2)
    assert text.startswith("(२)") and "उपदफा (१) मा" in text and "(३)" not in text


def test_extract_subsection_accepts_nepali_digits():
    assert extract_subsection(ACT, "३").startswith("(३)")


def test_extract_subsection_missing_returns_section():
    assert extract_subsection(ACT, 9).startswith("३.")


# ---------------------------------------------------------------- cache
def test_ttl_cache_lru_and_expiry():
    c = TTLCache(maxsize=2, ttl=0.05)
    c.set("a", 1); c.set("b", 2); c.get("a"); c.set("c", 3)
    assert c.get("b") is None and c.get("a") == 1
    time.sleep(0.06)
    assert c.get("a") is None


def test_normalize_query():
    assert normalize_query("  राहदानी  कसरी बनाउने? ") == normalize_query("राहदानी कसरी बनाउने")

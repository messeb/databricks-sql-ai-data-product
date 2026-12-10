"""Local stand-ins for Databricks AI functions, registered as DuckDB Python UDFs.

    ai_analyze_sentiment(text)            -> 'positive' | 'negative' | 'neutral' | 'mixed'
    ai_classify(text, 'a,b,c')            -> one of the labels (comma-separated, not an ARRAY)
    ai_query(prompt)                      -> free-text LLM completion

LLM backend: any OpenAI-compatible /chat/completions endpoint, configured by env vars:
    LLM_BASE_URL   e.g. http://localhost:11434/v1   (Ollama)  or  https://api.openai.com/v1
    LLM_MODEL      e.g. llama3.2  (default)
    LLM_API_KEY    only if the endpoint needs one

If LLM_BASE_URL is not set, a deterministic offline fallback is used (keyword rules), so the
example runs with no network and no model. The fallback is labelled as such in the output.
"""

from __future__ import annotations

import json
import os
import urllib.request

import duckdb
try:  # DuckDB 1.x
    from duckdb.typing import VARCHAR
except ImportError:  # DuckDB 2.x moved the type objects
    from duckdb.sqltypes import VARCHAR

_NEG = ("crash", "fail", "error", "wrong", "charged twice", "cancel", "disappoint", "frustrat", "slow", "cannot", "can't", "competitor", "refund", "delete all")
_POS = ("thanks for", "love", "excellent", "great", "easy to use", "quick help")


def llm_configured() -> bool:
    return bool(os.environ.get("LLM_BASE_URL"))


def llm_complete(prompt: str, max_tokens: int = 200) -> str:
    """One chat completion. Falls back to an offline stub when no endpoint is configured."""
    if not llm_configured():
        return "[offline fallback] " + prompt.split(":")[-1].strip()[:160]

    body = json.dumps(
        {
            "model": os.environ.get("LLM_MODEL", "llama3.2"),
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.2,
        }
    ).encode()
    headers = {"Content-Type": "application/json"}
    if key := os.environ.get("LLM_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions", data=body, headers=headers
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)["choices"][0]["message"]["content"].strip()


def _sentiment_fallback(text: str) -> str:
    t = text.lower()
    neg = any(w in t for w in _NEG)
    pos = any(w in t for w in _POS)
    if neg and pos:
        return "mixed"
    if neg:
        return "negative"
    if pos:
        return "positive"
    return "neutral"


def analyze_sentiment(text: str) -> str:
    if text is None:
        return None
    if llm_configured():
        answer = llm_complete(
            "Classify the sentiment of this customer message as exactly one word: "
            "positive, negative, neutral or mixed.\nMessage: " + text,
            max_tokens=5,
        ).lower()
        for label in ("positive", "negative", "neutral", "mixed"):
            if label in answer:
                return label
    return _sentiment_fallback(text)


def classify(text: str, labels_csv: str) -> str:
    if text is None:
        return None
    labels = [l.strip() for l in labels_csv.split(",") if l.strip()]
    if llm_configured():
        answer = llm_complete(
            f"Pick exactly one category from [{', '.join(labels)}] for this support message. "
            f"Reply with the category only.\nMessage: {text}",
            max_tokens=10,
        ).lower()
        for label in labels:
            if label.lower() in answer:
                return label
    t = text.lower()
    rules = [
        ("cancellation", ("cancel", "close our", "competitor")),
        ("billing", ("charged", "invoice", "price", "refund", "amount")),
        ("technical", ("crash", "error", "slow", "fails", "loads")),
        ("account", ("email", "colleague", "workspace", "password")),
        ("praise", ("thanks", "love", "excellent", "great")),
    ]
    for label, words in rules:
        if label in labels and any(w in t for w in words):
            return label
    return "other" if "other" in labels else labels[-1]


def register(con: duckdb.DuckDBPyConnection) -> None:
    """Register the UDFs on a connection, using the same names as the Databricks SQL."""
    con.create_function("ai_analyze_sentiment", analyze_sentiment, [VARCHAR], VARCHAR)
    con.create_function("ai_classify", classify, [VARCHAR, VARCHAR], VARCHAR)
    con.create_function("ai_query", lambda prompt: llm_complete(prompt), [VARCHAR], VARCHAR)
    con.create_function("normalize_ticket_text", normalize_text, [VARCHAR], VARCHAR)


def normalize_text(text: str) -> str:
    """Same logic as the Python UDF in sql/02_sql_udfs.sql."""
    if text is None:
        return None
    return " ".join(text.split()).lower()

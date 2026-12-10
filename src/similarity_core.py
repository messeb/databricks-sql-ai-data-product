"""Similar support tickets with TF-IDF and cosine similarity. Pure pandas and scikit-learn.

This is the classic, model-free way to find related tickets. For semantic search with embeddings
on Databricks, use Mosaic AI Vector Search (see README). The output schema is the same either way.
"""

from __future__ import annotations

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def top_similar(tickets: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    """tickets needs columns ticket_id and text. Returns ticket_id, neighbor_id, rank, similarity."""
    vectors = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1).fit_transform(tickets["text"])
    sims = cosine_similarity(vectors)
    ids = tickets["ticket_id"].to_numpy()
    rows = []
    for i in range(len(ids)):
        order = [j for j in sims[i].argsort()[::-1] if j != i][:k]
        for rank, j in enumerate(order, start=1):
            rows.append((ids[i], ids[j], rank, float(sims[i, j])))
    return pd.DataFrame(rows, columns=["ticket_id", "neighbor_id", "rank", "similarity"])

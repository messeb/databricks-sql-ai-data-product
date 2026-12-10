# Similar tickets

**What it shows:** how to find related tickets without a model or a vector index. Each ticket gets its three closest
matches, with a similarity score. An agent can then see that a new complaint looks like an old one that was already solved.

## How it works

Each ticket is turned into word weights (TF-IDF, with one- and two-word phrases). Tickets with similar word weights
have a cosine similarity close to 1. The example keeps the top three matches for each ticket.

The method lives in one shared file, `src/similarity_core.py`. Both versions call it, so they give the same answer.

## On Databricks

- File: `src/similar_tickets.py`. Job task: `similar_tickets`.
- Reads `support_tickets`, writes `similar_tickets` (ticket_id, neighbor_id, rank, similarity).

## Locally (DuckDB)

- File: `local/similar_local.py`. It reads `support_tickets` from DuckDB and writes `similar_tickets` to the same database.

## Limits

- The sample texts are generated from templates, so many tickets are identical. Those pairs score 1.0. Real data will look less clean.
- Word matching misses paraphrases. For meaning-based search, use embeddings with a vector index. Mosaic AI Vector Search is one option on Databricks. This example does not use it.

**Status:** runs locally. Databricks task not run in this environment.

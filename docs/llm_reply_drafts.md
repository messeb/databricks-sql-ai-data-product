# LLM reply drafts

**What it shows:** a language model writing a first draft of a reply to a support ticket. The example picks the most
negative tickets (negative or mixed sentiment) and asks the model for a short, polite draft. An agent can then review and send it.

## On Databricks

- File: `src/llm_reply_drafts.py`. Job task: `llm_reply_drafts`, which runs after the AI functions task.
- The script uses the Databricks SDK (`WorkspaceClient`) to call a serving endpoint with a system message and the ticket text.
- The endpoint comes from the job parameter `llm_endpoint`, which the bundle reads from `BUNDLE_VAR_llm_endpoint`.
- Results go to `support_reply_drafts` (ticket, category, text, draft).

```python
resp = w.serving_endpoints.query(
    name=args.llm_endpoint,
    messages=[
        ChatMessage(role=ChatMessageRole.SYSTEM, content=SYSTEM_PROMPT),
        ChatMessage(role=ChatMessageRole.USER, content=t["text"]),
    ],
    max_tokens=200,
    temperature=0.2,
)
```

## Locally (DuckDB)

- File: `local/llm_reply_drafts.py`.
- It calls `llm_complete()` in `local/ai_functions.py`, which sends an OpenAI-compatible chat request to `LLM_BASE_URL`.
- Without `LLM_BASE_URL`, it returns an offline fallback. The drafts are then not real replies; they show the pipeline only.
- Results go to the same table name, `support_reply_drafts`.

## Limits

- The system prompt tells the model not to promise refunds or dates. Read every draft before sending it.
- Drafts are not stored with a review status. Add one before using this in a live process.

**Status:** runs locally (offline fallback). Databricks task not run in this environment.

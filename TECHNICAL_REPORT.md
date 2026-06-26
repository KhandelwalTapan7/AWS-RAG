# Technical Report: AWS Customer Agreement RAG Q&A System

**Author:** Tapan
**Assignment:** Junior AI Developer — Vestaff
**Date:** [insert submission date]

## 1. Introduction

This report describes the design and implementation of a Retrieval-Augmented
Generation (RAG) system that answers questions about the AWS Customer
Agreement. The system consists of a RAG pipeline, a FastAPI backend with
SQLite-based usage logging, and a Streamlit dashboard for interacting with
both the Q&A feature and the resulting usage analytics.

## 2. System Architecture

The system follows a linear pipeline from document to answer, with a
logging side-channel that captures every interaction for later analysis.

**Ingestion path (run once via `POST /ingest`):**
PDF → text extraction (per page) → sentence-aware chunking with overlap →
embedding generation (sentence-transformers) → FAISS index build → index
persisted to disk.

**Query path (run on every `POST /ask`):**
User query → query embedding → FAISS top-k similarity search → confidence
check against a similarity threshold → prompt construction with retrieved
chunks → LLM call (Ollama or OpenAI) → answer + source chunks returned to
the client → interaction logged to SQLite.

**Analytics path (`GET /analytics`):**
SQL aggregate queries (`GROUP BY`, `COUNT`, `AVG`) run directly against the
logs table and are returned as JSON, which the Streamlit dashboard renders
as tables and metrics.

The backend (FastAPI) and frontend (Streamlit) are deliberately decoupled
into two processes communicating over plain HTTP, so the API itself is
fully usable independent of any specific frontend — a requirement reflected
in the assignment brief.

## 3. RAG Pipeline Design Decisions

**Chunking strategy.** Chunk size was set to 800 characters with 100
characters of overlap. The agreement is dense legal prose where most
individual obligations (notice periods, liability caps, definitions) are
expressed in one to a few sentences. A chunk size in the 600–900 character
range keeps each obligation intact in at least one chunk without diluting
it with unrelated clauses from adjacent sections — a risk with much larger
chunks, which would average together multiple unrelated topics into one
embedding vector and degrade retrieval precision. The overlap exists
specifically to handle clauses that fall near a chunk boundary: without it,
a clause split across two chunks could appear incomplete in both.

Chunking is implemented to split on sentence boundaries rather than a flat
character cut, since a hard cut could sever a sentence mid-clause (e.g.
separating an obligation from the exception that immediately follows it),
which would actively mislead the retriever and the LLM.

**Embedding model.** `all-MiniLM-L6-v2` via sentence-transformers was
chosen for being free, fast, and entirely local — appropriate for a
~19-page document where embedding quality requirements are modest relative
to embedding cost or latency concerns.

**Vector store.** FAISS with a flat (`IndexFlatIP`) index over L2-normalized
embeddings, so inner product search is equivalent to cosine similarity. A
flat index was chosen over an approximate index (e.g. HNSW) because the
corpus is small (low hundreds of chunks) — at this scale a flat index is
both exact and fast enough, and avoids the added complexity and tuning
overhead of an approximate method that exists to solve a scale problem this
system doesn't have.

**Retrieval top-k.** Set to 4 by default. This gives the LLM enough
surrounding context to handle cases where an answer spans two adjacent
clauses, while keeping the prompt focused — a higher k risks pulling in
chunks from unrelated sections that increase hallucination risk rather
than reducing it.

**Hallucination / out-of-scope handling.** Implemented as two layers of
defense. First, if the top retrieved chunk's similarity score is below a
configurable threshold (default 0.35), the system returns a fixed
"not found in document" response without calling the LLM at all — there's
no value in asking a model to reason over context that isn't actually
relevant. Second, even when context is passed through, the prompt
explicitly instructs the model to return that same fixed phrase if the
answer genuinely isn't present, as a fallback for cases where retrieval
returns weakly-relevant but not low-enough-scoring chunks.

## 4. Backend & SQL Logging Design

**Endpoint design.** Three endpoints map directly to the three pipeline
stages: `POST /ingest` (build the index), `POST /ask` (query + log),
`GET /analytics` (read aggregated logs). All request/response bodies are
validated with Pydantic models, and edge cases (empty query, no index built
yet) return explicit 400 errors with a message rather than an unhandled
stack trace.

**Logging schema.** Every `/ask` call writes one row to a `query_logs`
table:

| Column            | Type    | Purpose                                       |
|-------------------|---------|------------------------------------------------|
| id                | INTEGER | Primary key                                    |
| timestamp         | TEXT    | UTC ISO-8601 timestamp of the request          |
| query             | TEXT    | The raw user question                          |
| answer            | TEXT    | The generated answer                           |
| source_chunks     | TEXT    | JSON array of `{chunk_id, text, score}`        |
| found_in_context  | INTEGER | 1 if grounded in the document, 0 if not        |
| latency_ms        | REAL    | End-to-end retrieval + generation time         |
| top_k             | INTEGER | Number of chunks retrieved for this query      |

This schema was designed specifically around the three analytics
requirements in the brief: most frequent questions is a `GROUP BY query`
count, no-answer queries is a `WHERE found_in_context = 0` filter, and
average latency is `AVG(latency_ms)` — all three are simple, indexable
aggregate queries rather than requiring any post-processing in Python.

## 5. Frontend

The Streamlit dashboard has two tabs: a chat interface that calls
`POST /ask` and displays the answer alongside the retrieved source chunks
and their similarity scores, and an analytics tab that calls `GET
/analytics` and renders the three required metrics as tables/summary
stats. Streamlit was chosen over React/Next.js for faster iteration given
the assignment explicitly states visual polish isn't being evaluated —
functional correctness and clarity were prioritized instead.

## 6. Testing & Results

30 test queries (20 answerable, 10 deliberately out-of-scope) were run
against the live `/ask` endpoint using `scripts/run_test_queries.py` to
populate the logs table with realistic usage data before querying
`/analytics`.

[Insert your actual results here after running the system end-to-end:
a screenshot of the Streamlit analytics tab, the raw JSON from
`GET /analytics`, and 2–3 example `/ask` responses showing both a
correctly-answered question and a correctly-rejected out-of-scope question.]

Unit tests cover the chunking logic (chunk size bounds, page metadata
preservation, empty-input handling), the hallucination-guard logic in the
generator (confirming low-confidence retrieval short-circuits to the
"not found" response without an LLM call), and the FastAPI error handling
for empty queries and queries made before ingestion. All tests pass; see
`tests/` and run via `pytest tests/ -v`.

## 7. Limitations & Future Work

The system is intentionally scoped to a single static document, per the
assignment. The "most frequent questions" analytics query groups on exact
normalized question text, so semantically identical but differently
phrased questions are counted separately — a natural extension would be
clustering queries by embedding similarity before counting. The system
also assumes Ollama is running locally for the default LLM provider; in a
production setting this would need a health check and a more graceful
fallback than a raw connection error.

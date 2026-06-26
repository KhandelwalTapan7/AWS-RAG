import time

from fastapi import FastAPI, HTTPException

from app.analytics import get_full_analytics
from app.config import settings
from app.database import init_db
from app.logging_service import log_query
from app.rag.chunking import chunk_text
from app.rag.generator import generate_answer
from app.rag.pdf_loader import load_pdf_text
from app.rag.retriever import Retriever
from app.schemas import (
    AnalyticsResponse,
    AskRequest,
    AskResponse,
    IngestResponse,
    SourceChunk,
)

app = FastAPI(title="AWS Agreement RAG Q&A API")
retriever = Retriever()


@app.on_event("startup")
def startup():
    init_db()
    try:
        retriever.load_index()  # picks up an index from a previous /ingest call, if present
    except Exception:
        pass  # no index yet — fine, /ask will tell the caller to ingest first


@app.post("/ingest", response_model=IngestResponse)
def ingest():
    pages = load_pdf_text(settings.PDF_PATH)
    if not pages:
        raise HTTPException(status_code=400, detail="Could not extract any text from the PDF.")

    chunks = chunk_text(pages, chunk_size=settings.CHUNK_SIZE, overlap=settings.CHUNK_OVERLAP)
    retriever.build_index(chunks)

    return IngestResponse(
        status="success",
        num_chunks=len(chunks),
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")
    if not retriever.ready():
        raise HTTPException(status_code=400, detail="No document ingested yet. Call /ingest first.")

    start = time.perf_counter()
    top_k = request.top_k or settings.TOP_K

    chunks = retriever.retrieve(query, k=top_k)
    answer, found = generate_answer(query, chunks)
    latency_ms = (time.perf_counter() - start) * 1000

    sources = [
        SourceChunk(chunk_id=c["id"], text=c["text"], score=c["score"]) for c in chunks
    ]

    log_query(
        query=query,
        answer=answer,
        source_chunks=[s.dict() for s in sources],
        found_in_context=found,
        latency_ms=latency_ms,
        top_k=top_k,
    )

    return AskResponse(
        query=query,
        answer=answer,
        found_in_context=found,
        sources=sources,
        latency_ms=round(latency_ms, 2),
    )


@app.get("/analytics", response_model=AnalyticsResponse)
def analytics():
    return get_full_analytics()


@app.get("/health")
def health():
    return {"status": "ok", "index_ready": retriever.ready()}

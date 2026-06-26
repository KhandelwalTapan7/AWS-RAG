# Architecture Diagram (text form)

PDF (data/aws_customer_agreement.pdf)
   │
   ▼
pdf_loader.py        — extract text per page
   │
   ▼
chunking.py           — sentence-aware overlapping chunks
   │
   ▼
embeddings.py          — sentence-transformers (all-MiniLM-L6-v2)
   │
   ▼
vector_store.py        — FAISS flat index (cosine via normalized vectors)
   │
   ▼
retriever.py           — top-k nearest chunk lookup
   │
   ▼
generator.py            — prompt construction + LLM call (Ollama/OpenAI)
                           + "not found" guard on low similarity
   │
   ▼
FastAPI (app/main.py)
   POST /ingest   -> builds + saves index
   POST /ask      -> retrieve -> generate -> log to SQLite -> respond
   GET  /analytics -> SQL aggregate queries over logs table
   │
   ▼
Streamlit (frontend/streamlit_app.py) — separate process, calls FastAPI over HTTP

(Replace this with an actual diagram image for your submission if you'd like —
this text version is here so the structure is documented even without one.)

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central place for all tunable parameters, loaded from .env with sane defaults."""

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # "ollama" or "openai"
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 800))       # characters per chunk
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100)) # characters of overlap
    TOP_K = int(os.getenv("TOP_K", 4))

    DB_PATH = os.getenv("DB_PATH", "logs.db")
    VECTOR_STORE_DIR = os.getenv("VECTOR_STORE_DIR", "vector_store")
    PDF_PATH = os.getenv("PDF_PATH", "data/aws_customer_agreement.pdf")

    # Cosine similarity below this means "not confident enough" -> treat as not-found
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.35))


settings = Settings()

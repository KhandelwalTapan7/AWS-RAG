from app.config import settings
from app.rag.embeddings import EmbeddingModel
from app.rag.vector_store import FAISSVectorStore


class Retriever:
    """Owns the embedding model + vector index and exposes a simple retrieve() call."""

    def __init__(self):
        self.embedder = EmbeddingModel()
        self.store = None

    def ready(self) -> bool:
        return self.store is not None

    def build_index(self, chunks: list):
        texts = [c["text"] for c in chunks]
        embeddings = self.embedder.encode(texts)
        self.store = FAISSVectorStore(dim=embeddings.shape[1], store_dir=settings.VECTOR_STORE_DIR)
        self.store.build(embeddings, chunks)
        self.store.save()

    def load_index(self):
        self.store = FAISSVectorStore.load(settings.VECTOR_STORE_DIR)

    def retrieve(self, query: str, k: int = None):
        k = k or settings.TOP_K
        query_embedding = self.embedder.encode([query])
        return self.store.search(query_embedding, k=k)

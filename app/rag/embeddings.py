from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingModel:
    """Thin wrapper around sentence-transformers so the rest of the app
    doesn't need to know which embedding library/model is in use."""

    def __init__(self, model_name: str = None):
        self.model = SentenceTransformer(model_name or settings.EMBEDDING_MODEL)

    def encode(self, texts):
        # normalize_embeddings=True lets us use inner-product search as cosine similarity
        return self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

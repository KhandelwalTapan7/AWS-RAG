import json
import os

import faiss
import numpy as np


class FAISSVectorStore:
    """Flat FAISS index over normalized embeddings (inner product == cosine similarity).

    No external service to host — index lives on disk as two files:
    index.faiss (vectors) and chunks.json (the text + metadata + dim).
    """

    def __init__(self, dim: int, store_dir: str):
        self.dim = dim
        self.store_dir = store_dir
        self.index = faiss.IndexFlatIP(dim)
        self.chunks = []

    def build(self, embeddings: np.ndarray, chunks: list):
        self.dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(self.dim)
        self.index.add(embeddings.astype("float32"))
        self.chunks = chunks

    def search(self, query_embedding: np.ndarray, k: int = 4):
        scores, indices = self.index.search(query_embedding.astype("float32"), k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append({**self.chunks[idx], "score": float(score)})
        return results

    def save(self):
        os.makedirs(self.store_dir, exist_ok=True)
        faiss.write_index(self.index, os.path.join(self.store_dir, "index.faiss"))
        with open(os.path.join(self.store_dir, "chunks.json"), "w") as f:
            json.dump({"dim": self.dim, "chunks": self.chunks}, f)

    @classmethod
    def load(cls, store_dir: str):
        with open(os.path.join(store_dir, "chunks.json")) as f:
            data = json.load(f)
        store = cls(dim=data["dim"], store_dir=store_dir)
        store.index = faiss.read_index(os.path.join(store_dir, "index.faiss"))
        store.chunks = data["chunks"]
        return store

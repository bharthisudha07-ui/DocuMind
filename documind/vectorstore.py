import faiss
import numpy as np


class VectorStore:
    """FAISS inner-product index over normalized vectors (= cosine similarity)."""

    def __init__(self, dim):
        self.index = faiss.IndexFlatIP(dim)
        self.metadata = []

    def add(self, vectors, chunks):
        self.index.add(np.asarray(vectors, dtype="float32"))
        self.metadata.extend(chunks)

    def search(self, query_vec, k=4):
        if self.index.ntotal == 0:
            return []
        scores, ids = self.index.search(
            np.asarray(query_vec, dtype="float32").reshape(1, -1),
            min(k, self.index.ntotal))
        return [{**self.metadata[i], "score": float(s)}
                for s, i in zip(scores[0], ids[0]) if i != -1]

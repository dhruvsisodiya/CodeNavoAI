import faiss
import numpy as np


class VectorStore:

    def __init__(self, dimension=384):
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks = []

    def add(self, embeddings, chunks):
        embeddings = np.asarray(embeddings, dtype=np.float32)

        if len(embeddings) != len(chunks):
            raise ValueError("Embeddings and chunks must match")

        self.index.add(embeddings)
        self.chunks.extend(chunks)

    def search(self, query_embedding, top_k=5):
        if self.index.ntotal == 0:
            return []

        query = np.asarray(
            query_embedding,
            dtype=np.float32
        ).reshape(1, -1)

        scores, indices = self.index.search(
            query,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(scores[0], indices[0]):
            if index >= 0:
                results.append({
                    **self.chunks[index],
                    "score": float(score)
                })

        return results
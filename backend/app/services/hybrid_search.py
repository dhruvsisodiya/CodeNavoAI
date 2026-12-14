from backend.app.services.embeddings import EmbeddingService
from backend.app.services.keyword_search import KeywordSearch
from backend.app.services.vector_store import VectorStore


class HybridSearch:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.keyword_search = KeywordSearch()

        self.semantic_weight = 0.75
        self.keyword_weight = 0.25

    def build(self, chunks):
        self.vector_store = VectorStore()
        self.keyword_search.build(chunks)

        if not chunks:
            return

        texts = [
            f"{chunk.get('file', '')}\n"
            f"{chunk.get('name', '')}\n"
            f"{chunk['code']}"
            for chunk in chunks
        ]

        embeddings = self.embedding_service.generate_embeddings(
            texts
        )

        self.vector_store.add(embeddings, chunks)

    def search(self, query, top_k=5):
        if not query.strip() or top_k <= 0:
            return []

        query_embedding = (
            self.embedding_service.generate_embeddings([query])
        )

        semantic_results = self.vector_store.search(
            query_embedding,
            top_k=top_k * 3
        )

        keyword_results = self.keyword_search.search(
            query,
            top_k=top_k * 3
        )

        combined = {}
        rrf_k = 60

        weighted_results = [
            (semantic_results, self.semantic_weight),
            (keyword_results, self.keyword_weight)
        ]

        for results, weight in weighted_results:
            for rank, chunk in enumerate(results, start=1):

                key = (
                    chunk["file"],
                    chunk["start_line"],
                    chunk["end_line"]
                )

                if key not in combined:
                    combined[key] = {
                        **chunk,
                        "score": 0.0
                    }

                combined[key]["score"] += (
                    weight / (rrf_k + rank)
                )

        ranked_results = sorted(
            combined.values(),
            key=lambda item: item["score"],
            reverse=True
        )

        return ranked_results[:top_k]
import re

from rank_bm25 import BM25Okapi


class KeywordSearch:

    def __init__(self):
        self.chunks = []
        self.index = None

    def tokenize(self, text):
        return re.findall(r"\w+", text.lower())

    def build(self, chunks):
        self.chunks = chunks
        self.index = None

        if not chunks:
            return

        corpus = [
            self.tokenize(
                f"{chunk.get('file', '')} "
                f"{chunk.get('name', '')} "
                f"{chunk['code']}"
            )
            for chunk in chunks
        ]

        if any(corpus):
            self.index = BM25Okapi(corpus)

    def search(self, query, top_k=5):
        if self.index is None or top_k <= 0:
            return []

        scores = self.index.get_scores(
            self.tokenize(query)
        )

        indices = scores.argsort()[::-1][:top_k]

        return [
            {
                **self.chunks[i],
                "score": float(scores[i])
            }
            for i in indices
            if scores[i] > 0
        ]
    
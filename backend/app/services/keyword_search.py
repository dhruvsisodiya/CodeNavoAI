import re

from rank_bm25 import BM25Okapi


class KeywordSearch:

    def __init__(self):
        self.chunks = []
        self.index = None

    def tokenize(self, text):
        text = re.sub(
            r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text
        )

        text = re.sub(
            r"([a-z0-9])([A-Z])", r"\1 \2", text
        )

        text = text.replace("_", " ")

        return re.findall(r"[a-z0-9]+", text.lower())

    def build(self, chunks):
        self.chunks = chunks
        self.index = None

        if not chunks:
            return

        corpus = [
            self.tokenize(
                f"{chunk.get('file', '')} "
                f"{chunk.get('file', '')} "
                f"{chunk.get('name', '')} "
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

        tokens = self.tokenize(query)

        if not tokens:
            return []

        scores = self.index.get_scores(tokens)

        indices = scores.argsort()[::-1][:top_k]

        return [
            {
                **self.chunks[i],
                "score": float(scores[i])
            }
            for i in indices
            if scores[i] > 0
        ]
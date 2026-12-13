import numpy as np

from backend.app.services.vector_store import VectorStore


def test_empty_vector_store():
    store = VectorStore()

    query = np.zeros(384, dtype=np.float32)

    assert store.search(query) == []


def test_vector_retrieval():
    store = VectorStore()

    embeddings = np.zeros((2, 384), dtype=np.float32)

    embeddings[0, 0] = 1
    embeddings[1, 1] = 1

    chunks = [
        {"file": "auth.py", "code": "login"},
        {"file": "math.py", "code": "addition"},
    ]

    store.add(embeddings, chunks)

    results = store.search(embeddings[0], top_k=1)

    assert len(results) == 1
    assert results[0]["file"] == "auth.py"


def test_top_k_limit():
    store = VectorStore()

    embeddings = np.zeros((1, 384), dtype=np.float32)
    embeddings[0, 0] = 1

    store.add(
        embeddings,
        [{"file": "example.py", "code": "example"}],
    )

    results = store.search(embeddings[0], top_k=10)

    assert len(results) == 1
import csv
import statistics
import time
from pathlib import Path

from backend.app.services.hybrid_search import HybridSearch
from backend.app.services.repository import ingest_repository


REPOSITORY = "https://github.com/sohans8/career-forge-ai"
TOP_K = 5

QUESTIONS = [
    ("How are career recommendations generated?",
     "backend/app/services/recommendation_service.py"),

    ("How does the system find suitable colleges?",
     "backend/app/services/college_service.py"),

    ("How is a student's career roadmap generated?",
     "backend/app/services/roadmap_service.py"),

    ("How does the AI mentor respond to students?",
     "backend/app/services/mentor_service.py"),

    ("How does the application generate resumes?",
     "backend/app/services/resume_service.py"),

    ("How does retrieval augmented generation work?",
     "backend/app/services/rag_service.py"),

    ("How are language model requests handled?",
     "backend/app/services/llm_service.py"),

    ("How is career guidance provided?",
     "backend/app/services/guidance_service.py"),

    ("How is application data loaded?",
     "backend/app/services/data_service.py"),

    ("How are API request schemas defined?",
     "backend/app/models/schemas.py"),

    ("How are recommendation API endpoints implemented?",
     "backend/app/routes/recommendation.py"),

    ("How is the machine learning model trained?",
     "backend/ml/train.py"),

    ("How is model performance evaluated?",
     "backend/ml/evaluate.py"),

    ("How is synthetic student data generated?",
     "backend/ml/data/generate_synthetic_dataset.py"),

    ("How are noisy datasets generated?",
     "backend/ml/robustness/generate_noisy_datasets.py"),

    ("How does the frontend communicate with the backend?",
     "frontend/src/services/api.js"),

    ("How is the student assessment displayed?",
     "frontend/src/views/AssessmentView.jsx"),

    ("How is the resume page implemented?",
     "frontend/src/pages/ResumePage.jsx"),

    ("How does the onboarding wizard work?",
     "frontend/src/components/OnboardingWizard.jsx"),

    ("How is the student profile context managed?",
     "frontend/src/context/ProfileContext.jsx"),
]


def retrieve(engine, method, question):
    if method == "semantic":
        embedding = engine.embedding_service.generate_embeddings(
            [question]
        )
        return engine.vector_store.search(
            embedding, top_k=TOP_K
        )

    if method == "keyword":
        return engine.keyword_search.search(
            question, top_k=TOP_K
        )

    return engine.search(question, top_k=TOP_K)


def evaluate(engine, method):
    rows = []

    for question, expected_file in QUESTIONS:
        start = time.perf_counter()

        results = retrieve(engine, method, question)

        latency = (time.perf_counter() - start) * 1000

        rank = next(
            (
                position
                for position, result in enumerate(
                    results, start=1
                )
                if result["file"] == expected_file
            ),
            0,
        )

        rows.append({
            "method": method,
            "question": question,
            "expected_file": expected_file,
            "retrieved_files": " | ".join(
                result["file"] for result in results
            ),
            "rank": rank,
            "hit_at_1": int(rank == 1),
            "hit_at_3": int(1 <= rank <= 3),
            "hit_at_5": int(1 <= rank <= 5),
            "reciprocal_rank": 1 / rank if rank else 0,
            "latency_ms": round(latency, 2),
        })

    return rows


def summarize(method, rows):
    print(f"\n{'=' * 45}")
    print(method.upper())
    print("=" * 45)

    for k in (1, 3, 5):
        rate = statistics.mean(
            row[f"hit_at_{k}"] for row in rows
        )
        print(f"Hit Rate@{k}: {rate:.2%}")

    mrr = statistics.mean(
        row["reciprocal_rank"] for row in rows
    )

    latencies = [
        row["latency_ms"] for row in rows
    ]

    p95 = statistics.quantiles(
        latencies, n=100, method="inclusive"
    )[94]

    print(f"MRR@5: {mrr:.4f}")
    print(f"Average latency: {statistics.mean(latencies):.2f} ms")
    print(f"P95 latency: {p95:.2f} ms")


def main():
    print("CodeNavoAI Retrieval Benchmark")
    print(f"Repository: {REPOSITORY}")
    print(f"Questions: {len(QUESTIONS)}")

    start = time.perf_counter()

    repository = ingest_repository(REPOSITORY)

    engine = HybridSearch()
    engine.build(repository["chunks"])

    indexing_time = time.perf_counter() - start

    print(f"Files: {repository['total_files']}")
    print(f"Chunks: {repository['total_chunks']}")
    print(f"Indexing time: {indexing_time:.2f} seconds")

    indexed_files = {
        chunk["file"]
        for chunk in repository["chunks"]
    }

    missing = {
        expected
        for _, expected in QUESTIONS
        if expected not in indexed_files
    }

    if missing:
        raise RuntimeError(
            f"Expected files missing from index: {missing}"
        )

    methods = ["semantic", "keyword", "hybrid"]

    # Warm up each retrieval method before measurement.
    for method in methods:
        retrieve(engine, method, "career recommendation")

    all_rows = []

    for method in methods:
        rows = evaluate(engine, method)
        summarize(method, rows)
        all_rows.extend(rows)

    output = Path(__file__).with_name(
        "retrieval_results.csv"
    )

    with output.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=list(all_rows[0])
        )
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\nResults saved to: {output}")
    print(f"Total measured queries: {len(all_rows)}")


if __name__ == "__main__":
    main()
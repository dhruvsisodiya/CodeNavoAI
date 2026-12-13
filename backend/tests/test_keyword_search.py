from backend.app.services.keyword_search import KeywordSearch


def test_empty_index():
    search = KeywordSearch()
    search.build([])

    assert search.search("authentication") == []


def test_keyword_retrieval():
    search = KeywordSearch()

    chunks = [
        {
            "file": "auth.py",
            "name": "login",
            "code": "authenticate password credentials",
        },
        {
            "file": "math.py",
            "name": "addition",
            "code": "add two numbers",
        },
        {
            "file": "report.py",
            "name": "report",
            "code": "generate monthly report",
        },
    ]

    search.build(chunks)

    results = search.search("authenticate")

    assert len(results) > 0
    assert results[0]["file"] == "auth.py"


def test_unrelated_query():
    search = KeywordSearch()

    search.build([
        {
            "file": "math.py",
            "name": "addition",
            "code": "add numbers",
        }
    ])

    assert search.search("elephant") == []
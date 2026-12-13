from backend.app.services.chunker import chunk_text


def test_empty_text():
    assert chunk_text("", "empty.md", "Markdown") == []


def test_small_text():
    chunks = chunk_text("Hello world", "readme.md", "Markdown")

    assert len(chunks) == 1
    assert chunks[0]["code"] == "Hello world"


def test_large_text():
    source = "\n".join(f"Line {i}" for i in range(120))

    chunks = chunk_text(source, "large.md", "Markdown")

    assert len(chunks) > 1


def test_chunk_overlap():
    source = "\n".join(f"Line {i}" for i in range(100))

    chunks = chunk_text(source, "large.md", "Markdown")

    assert chunks[1]["start_line"] <= chunks[0]["end_line"]


def test_chunk_metadata():
    chunks = chunk_text("Example", "test.md", "Markdown")

    assert chunks[0]["file"] == "test.md"
    assert chunks[0]["language"] == "Markdown"
    assert chunks[0]["start_line"] == 1
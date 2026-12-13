from backend.app.services.parser import parse_python_code


def test_parse_function():
    source = "def add(a, b):\n    return a + b"

    chunks = parse_python_code(source, "example.py")

    assert len(chunks) == 1
    assert chunks[0]["name"] == "add"
    assert chunks[0]["type"] == "function"


def test_parse_class():
    source = "class Example:\n    pass"

    chunks = parse_python_code(source, "example.py")

    assert len(chunks) == 1
    assert chunks[0]["name"] == "Example"
    assert chunks[0]["type"] == "class"


def test_parse_async_function():
    source = "async def fetch():\n    return 1"

    chunks = parse_python_code(source, "example.py")

    assert chunks[0]["name"] == "fetch"


def test_invalid_syntax():
    assert parse_python_code("def :", "bad.py") == []


def test_empty_source():
    assert parse_python_code("", "empty.py") == []


def test_line_metadata():
    source = "\ndef hello():\n    return 'hello'"

    chunks = parse_python_code(source, "hello.py")

    assert chunks[0]["start_line"] == 2
    assert chunks[0]["end_line"] == 3
    assert chunks[0]["file"] == "hello.py"
    assert chunks[0]["language"] == "Python"
    
from backend.app.services.js_parser import parse_js_code


def test_javascript_function():
    source = "function add(a, b) { return a + b; }"

    chunks = parse_js_code(source, "app.js", "JavaScript")

    assert any(chunk["name"] == "add" for chunk in chunks)


def test_arrow_function():
    source = "const greet = () => 'hello';"

    chunks = parse_js_code(source, "app.js", "JavaScript")

    assert any(chunk["name"] == "greet" for chunk in chunks)


def test_javascript_class():
    source = "class User { constructor() {} }"

    chunks = parse_js_code(source, "app.js", "JavaScript")

    assert any(chunk["name"] == "User" for chunk in chunks)


def test_typescript_interface():
    source = "interface User { name: string; }"

    chunks = parse_js_code(source, "app.ts", "TypeScript")

    assert any(chunk["name"] == "User" for chunk in chunks)


def test_empty_javascript():
    assert parse_js_code("", "empty.js", "JavaScript") == []
    
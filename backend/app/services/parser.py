import ast


def parse_python_code(source: str, file_path: str):
    chunks = []

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return chunks

    for node in ast.walk(tree):

        if isinstance(node, (
            ast.FunctionDef,
            ast.AsyncFunctionDef,
            ast.ClassDef
        )):

            chunk_type = (
                "class"
                if isinstance(node, ast.ClassDef)
                else "function"
            )

            chunks.append({
                "file": file_path,
                "name": node.name,
                "type": chunk_type,
                "language": "Python",
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "code": ast.get_source_segment(source, node)
            })

    return chunks
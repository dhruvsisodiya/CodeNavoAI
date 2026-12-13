import ast


class DependencyParser:

    def parse_python_imports(self, source: str):

        imports = []

        try:
            tree = ast.parse(source)
        except SyntaxError:
            return imports

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for alias in node.names:

                    imports.append({
                        "module": alias.name,
                        "line": node.lineno,
                        "type": "import",
                        "level": 0,
                        "names": []
                    })

            elif isinstance(node, ast.ImportFrom):

                imports.append({
                    "module": node.module or "",
                    "line": node.lineno,
                    "type": "from_import",
                    "level": node.level,
                    "names": [
                        alias.name for alias in node.names
                    ]
                })

        return imports
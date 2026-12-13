import ast

from tree_sitter import Language, Parser

import tree_sitter_javascript
import tree_sitter_typescript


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

    def parse_js_imports(self, source, extension=".js"):

        if extension == ".ts":
            language = Language(
                tree_sitter_typescript.language_typescript()
            )

        elif extension == ".tsx":
            language = Language(
                tree_sitter_typescript.language_tsx()
            )

        else:
            language = Language(
                tree_sitter_javascript.language()
            )

        parser = Parser(language)

        tree = parser.parse(source.encode("utf-8"))

        imports = []

        def add_import(node, source_node):

            if source_node is None:
                return

            if source_node.type != "string":
                return

            module = source_node.text.decode("utf-8")[1:-1]

            imports.append({
                "module": module,
                "line": node.start_point.row + 1,
                "type": node.type
            })

        def visit(node):

            if node.type in {
                "import_statement",
                "export_statement"
            }:

                add_import(
                    node,
                    node.child_by_field_name("source")
                )

            elif node.type == "call_expression":

                function = node.child_by_field_name(
                    "function"
                )

                arguments = node.child_by_field_name(
                    "arguments"
                )

                if function and arguments:

                    name = function.text.decode("utf-8")

                    if name in {"require", "import"}:

                        children = arguments.named_children

                        if children:
                            add_import(node, children[0])

            for child in node.children:
                visit(child)

        visit(tree.root_node)

        return imports
import tree_sitter_javascript
import tree_sitter_typescript
from tree_sitter import Language, Parser

JS_LANGUAGE = Language(tree_sitter_javascript.language())
TS_LANGUAGE = Language(tree_sitter_typescript.language_typescript())
TSX_LANGUAGE = Language(tree_sitter_typescript.language_tsx())

NODE_TYPES = {
    "function_declaration": "function",
    "class_declaration": "class",
    "arrow_function": "function",
    "method_definition": "method",
    "function_expression": "function",
    "interface_declaration": "interface",
    "type_alias_declaration": "type",
}


def parse_js_code(source: str, file_path: str, language: str):
    if language == "TypeScript React":
        parser = Parser(TSX_LANGUAGE)
    elif language == "TypeScript":
        parser = Parser(TS_LANGUAGE)
    else:
        parser = Parser(JS_LANGUAGE)

    source_bytes = source.encode("utf-8")
    tree = parser.parse(source_bytes)

    chunks = []

    def visit(node):
        if node.type in NODE_TYPES:
            name_node = node.child_by_field_name("name")

            if (
                name_node is None
                and node.parent
                and node.parent.type == "variable_declarator"
            ):
                name_node = node.parent.child_by_field_name("name")

            name = (
                name_node.text.decode("utf-8")
                if name_node
                else "anonymous"
            )

            chunks.append({
                "file": file_path,
                "name": name,
                "type": NODE_TYPES[node.type],
                "language": language,
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
                "code": node.text.decode("utf-8"),
            })

        for child in node.children:
            visit(child)

    visit(tree.root_node)

    return chunks
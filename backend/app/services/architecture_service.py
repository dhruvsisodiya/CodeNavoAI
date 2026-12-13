import posixpath
from pathlib import PurePosixPath
from typing import ClassVar

import networkx as nx

from backend.app.services.dependency_parser import DependencyParser


class ArchitectureService:

    LANGUAGES: ClassVar[dict[str, str]] = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "React",
        ".ts": "TypeScript",
        ".tsx": "TypeScript React"
    }

    JS_EXTENSIONS: ClassVar[list[str]] = [
        ".js", ".jsx", ".ts", ".tsx"
    ]

    def __init__(self):
        self.parser = DependencyParser()

    def module_name(self, file_path):

        path = file_path.removesuffix(".py")

        if path.endswith("/__init__"):
            path = path.removesuffix("/__init__")

        return path.replace("/", ".")

    def resolve_python_import(
        self, file_path, dependency, modules
    ):

        module = dependency["module"]
        level = dependency["level"]

        if level > 0:

            package = list(
                PurePosixPath(file_path).parent.parts
            )

            remove_count = level - 1

            if remove_count > len(package):
                return []

            if remove_count:
                package = package[:-remove_count]

            if module:
                package.extend(module.split("."))

            module = ".".join(package)

        candidates = [module]

        for name in dependency.get("names", []):

            candidate = (
                f"{module}.{name}"
                if module else name
            )

            candidates.append(candidate)

        return sorted({
            modules[candidate]
            for candidate in candidates
            if candidate in modules
        })

    def resolve_js_import(
        self, file_path, dependency, files
    ):

        module = dependency["module"]

        if not module.startswith("."):
            return []

        parent = str(
            PurePosixPath(file_path).parent
        )

        base = posixpath.normpath(
            posixpath.join(parent, module)
        )

        candidates = [base]

        for extension in self.JS_EXTENSIONS:

            candidates.append(base + extension)

            candidates.append(
                f"{base}/index{extension}"
            )

        for candidate in candidates:

            if candidate in files:
                return [candidate]

        return []

    def build_graph(self, files):

        graph = nx.DiGraph()

        supported_files = {
            path: source
            for path, source in files.items()
            if PurePosixPath(path).suffix
            in self.LANGUAGES
        }

        modules = {
            self.module_name(path): path
            for path in supported_files
            if path.endswith(".py")
        }

        for path in supported_files:

            extension = PurePosixPath(path).suffix

            graph.add_node(
                path,
                language=self.LANGUAGES[extension]
            )

        for path, source in supported_files.items():

            extension = PurePosixPath(path).suffix

            if extension == ".py":

                dependencies = (
                    self.parser.parse_python_imports(
                        source
                    )
                )

                for dependency in dependencies:

                    targets = self.resolve_python_import(
                        path, dependency, modules
                    )

                    for target in targets:

                        if target != path:
                            graph.add_edge(path, target)

            else:

                dependencies = (
                    self.parser.parse_js_imports(
                        source, extension
                    )
                )

                for dependency in dependencies:

                    targets = self.resolve_js_import(
                        path,
                        dependency,
                        supported_files
                    )

                    for target in targets:

                        if target != path:
                            graph.add_edge(path, target)

        circular_groups = [
            sorted(group)
            for group in nx.strongly_connected_components(
                graph
            )
            if len(group) > 1
        ]

        nodes = []

        for node in graph.nodes:

            nodes.append({
                "id": node,
                "label": PurePosixPath(node).name,
                "language": graph.nodes[node]["language"],
                "incoming": graph.in_degree(node),
                "outgoing": graph.out_degree(node)
            })

        edges = []

        for index, (source, target) in enumerate(
            graph.edges
        ):

            edges.append({
                "id": f"edge-{index}",
                "source": source,
                "target": target
            })

        important_modules = sorted(
            nodes,
            key=lambda node: (
                node["incoming"] + node["outgoing"]
            ),
            reverse=True
        )[:10]

        return {
            "total_nodes": graph.number_of_nodes(),
            "total_edges": graph.number_of_edges(),
            "nodes": nodes,
            "edges": edges,
            "has_circular_dependencies": bool(
                circular_groups
            ),
            "circular_dependencies": circular_groups,
            "important_modules": important_modules
        }

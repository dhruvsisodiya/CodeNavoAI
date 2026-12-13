import networkx as nx

from pathlib import PurePosixPath

from backend.app.services.dependency_parser import DependencyParser


class ArchitectureService:

    def __init__(self):
        self.parser = DependencyParser()

    def module_name(self, file_path):

        path = file_path.removesuffix(".py")

        if path.endswith("/__init__"):
            path = path.removesuffix("/__init__")

        return path.replace("/", ".")

    def resolve_import(self, file_path, dependency, modules):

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

        return list({
            modules[candidate]
            for candidate in candidates
            if candidate in modules
        })

    def build_graph(self, files):

        graph = nx.DiGraph()

        python_files = {
            path: source
            for path, source in files.items()
            if path.endswith(".py")
        }

        modules = {
            self.module_name(path): path
            for path in python_files
        }

        for path in python_files:

            graph.add_node(
                path,
                language="Python"
            )

        for path, source in python_files.items():

            imports = self.parser.parse_python_imports(
                source
            )

            for dependency in imports:

                targets = self.resolve_import(
                    path,
                    dependency,
                    modules
                )

                for target in targets:

                    if target != path:

                        graph.add_edge(
                            path,
                            target
                        )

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
                "language": "Python",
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
    
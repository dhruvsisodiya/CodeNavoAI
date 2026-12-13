from backend.app.services.architecture_service import ArchitectureService


def test_empty_architecture():
    result = ArchitectureService().build_graph({})

    assert result["total_nodes"] == 0
    assert result["total_edges"] == 0


def test_python_dependency():
    files = {
        "main.py": "import utils",
        "utils.py": "def helper(): pass",
    }

    result = ArchitectureService().build_graph(files)

    assert result["total_nodes"] == 2
    assert result["total_edges"] == 1


def test_circular_dependency():
    files = {
        "a.py": "import b",
        "b.py": "import a",
    }

    result = ArchitectureService().build_graph(files)

    assert result["has_circular_dependencies"] is True


def test_external_dependency():
    files = {
        "main.py": "import numpy",
    }

    result = ArchitectureService().build_graph(files)

    assert result["total_edges"] == 0


def test_javascript_dependency():
    files = {
        "app.js": "import helper from './utils';",
        "utils.js": "export default function helper() {}",
    }

    result = ArchitectureService().build_graph(files)

    assert result["total_nodes"] == 2
    assert result["total_edges"] == 1


def test_relative_python_dependency():
    files = {
        "app/main.py": "from . import utils",
        "app/utils.py": "def helper(): pass",
    }

    result = ArchitectureService().build_graph(files)

    assert result["total_edges"] == 1
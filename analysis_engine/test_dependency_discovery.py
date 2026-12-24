
from pathlib import Path

from analyzers.dependency import DependencyAnalyzer
from indexing.models import FileMetadata, RepositoryIndex


def test_dependency_discovery():

    repository_index = RepositoryIndex(
        root_path=Path("."),
        files=(
            FileMetadata(
                Path("backend/requirements.txt"),
                ".txt",
                100,
            ),
            FileMetadata(
                Path("frontend/package.json"),
                ".json",
                200,
            ),
            FileMetadata(
                Path("services/payment/pyproject.toml"),
                ".toml",
                300,
            ),
            FileMetadata(
                Path("README.md"),
                ".md",
                400,
            ),
        ),
        total_files=4,
        total_size_bytes=1000,
    )

    analyzer = DependencyAnalyzer()

    result = analyzer.discover_manifests(repository_index)

    print(result)

    assert len(result) == 3

    assert result[0]["path"] == "backend/requirements.txt"
    assert result[0]["ecosystem"] == "Python"

    assert result[1]["path"] == "frontend/package.json"
    assert result[1]["ecosystem"] == "Node.js"

    assert result[2]["path"] == "services/payment/pyproject.toml"
    assert result[2]["ecosystem"] == "Python"

    print("All tests passed!")


if __name__ == "__main__":
    test_dependency_discovery()

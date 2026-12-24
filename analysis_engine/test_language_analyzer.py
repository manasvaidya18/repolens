
from pathlib import Path

from analyzers.language import LanguageAnalyzer
from indexing.models import FileMetadata, RepositoryIndex


def test_language_analyzer():

    repository_index = RepositoryIndex(
        root_path=Path("."),
        files=(
            FileMetadata(Path("main.py"), ".py", 6000),
            FileMetadata(Path("app.js"), ".js", 3000),
            FileMetadata(Path("style.css"), ".css", 1000),
            FileMetadata(Path("data.xyz"), ".xyz", 0),
        ),
        total_files=4,
        total_size_bytes=10000,
    )

    analyzer = LanguageAnalyzer()
    result = analyzer.analyze(repository_index)

    print(result)

    assert result["languages"]["Python"]["files"] == 1
    assert result["languages"]["Python"]["percentage"] == 60.0

    assert result["languages"]["JavaScript"]["percentage"] == 30.0

    assert result["languages"]["CSS"]["percentage"] == 10.0

    assert result["languages"]["Other"]["files"] == 1
    assert result["languages"]["Other"]["percentage"] == 0.0

    print("All tests passed!")


if __name__ == "__main__":
    test_language_analyzer()

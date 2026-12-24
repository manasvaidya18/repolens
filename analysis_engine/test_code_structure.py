
from pathlib import Path

from indexing.models import FileMetadata, RepositoryIndex
from analyzers.code_structure import CodeStructureAnalyzer


def main():

    root_path = Path("test_repository")
    root_path.mkdir(exist_ok=True)

    test_file = root_path / "sample.py"

    test_file.write_text(
        '''# This is a comment

x = 10
y = "# not a comment"

"""
This is a docstring.
"""

print(x + y.__len__())  # inline comment
''',
        encoding="utf-8",
    )

    file_metadata = FileMetadata(
        relative_path=Path("sample.py"),
        extension=".py",
        size_bytes=test_file.stat().st_size,
    )

    repository_index = RepositoryIndex(
        root_path=root_path,
        files=(file_metadata,),
        total_files=1,
        total_size_bytes=test_file.stat().st_size,
    )

    analyzer = CodeStructureAnalyzer()

    result = analyzer.analyze(repository_index)

    print(result)


if __name__ == "__main__":
    main()

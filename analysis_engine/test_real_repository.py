
from pathlib import Path

from indexing.repository_scanner import RepositoryScanner
from analyzers.code_structure import CodeStructureAnalyzer


def main():

    repository_path = Path(
        r"C:\Users\MANAS\OneDrive\Desktop\repolens"
    )

    repository_index = RepositoryScanner.scan(repository_path)

    print("Total indexed files:", repository_index.total_files)

    analyzer = CodeStructureAnalyzer()

    result = analyzer.analyze(repository_index)

    print("\nCode Structure Analysis:")
    print(result)


if __name__ == "__main__":
    main()

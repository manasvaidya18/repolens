
from pathlib import Path

from indexing.repository_scanner import RepositoryScanner
from analysis.engine import AnalysisEngine


def main():

    repository_path = Path(
        r"C:\Users\MANAS\OneDrive\Desktop\repolens"
    )

    repository_index = RepositoryScanner.scan(repository_path)

    engine = AnalysisEngine()

    results = engine.analyze(repository_index)

    for analyzer, result in results.items():
        print(f"\n{analyzer}:")
        print(result)


if __name__ == "__main__":
    main()

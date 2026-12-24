
from pathlib import Path
from tempfile import TemporaryDirectory

from analyzers.dependency import DependencyAnalyzer
from indexing.models import FileMetadata, RepositoryIndex


def test_dependency_analyzer():

    with TemporaryDirectory() as temp_dir:

        root = Path(temp_dir)

        files = {
            "backend/requirements.txt": """
django==5.2.15
requests>=2.31
""",
            "frontend/package.json": """
{
    "dependencies": {
        "react": "^19.0.0"
    },
    "devDependencies": {
        "vite": "^6.0.0"
    }
}
""",
            "services/payment/pyproject.toml": """
[project]
dependencies = [
    "django>=5.0",
    "stripe>=11.0"
]
""",
            "services/payment/pom.xml": """
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <dependencies>
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-core</artifactId>
            <version>6.2.0</version>
        </dependency>
    </dependencies>
</project>
"""
        }

        for relative_path, content in files.items():

            file_path = root / relative_path

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            file_path.write_text(content, encoding="utf-8")

        file_metadata = tuple(
            FileMetadata(
                relative_path=Path(relative_path),
                extension=Path(relative_path).suffix.lower(),
                size_bytes=(root / relative_path).stat().st_size,
            )
            for relative_path in files
        )

        repository_index = RepositoryIndex(
            root_path=root,
            files=file_metadata,
            total_files=len(file_metadata),
            total_size_bytes=sum(
                file.size_bytes for file in file_metadata
            ),
        )

        analyzer = DependencyAnalyzer()

        result = analyzer.analyze(repository_index)

        print(result)

        assert result["total_dependencies"] == 7

        ecosystems = result["ecosystems"]

        assert ecosystems["Python"]["total"] == 4
        assert ecosystems["Node.js"]["total"] == 2
        assert ecosystems["Java"]["total"] == 1

        python_dependencies = ecosystems["Python"]["dependencies"]

        # Django appears in two manifests.
        django_dependencies = [
            dependency
            for dependency in python_dependencies
            if dependency["name"] == "django"
        ]

        assert len(django_dependencies) == 2

        assert {
            dependency["source_file"]
            for dependency in django_dependencies
        } == {
            "backend/requirements.txt",
            "services/payment/pyproject.toml",
        }

        print("All integration tests passed!")


if __name__ == "__main__":
    test_dependency_analyzer()

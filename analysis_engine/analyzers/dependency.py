
from analyzers.base import BaseAnalyzer
from analyzers.requirements_parser import parse_requirements
from analyzers.pyproject_parser import parse_pyproject
from analyzers.package_json_parser import parse_package_json
from analyzers.pom_parser import parse_pom
from analyzers.pipfile_parser import parse_pipfile

DEPENDENCY_FILES = {
    "requirements.txt": ("Python", parse_requirements),
    "pyproject.toml": ("Python", parse_pyproject),
    "pipfile": ("Python", parse_pipfile),
    "package.json": ("Node.js", parse_package_json),
    "pom.xml": ("Java", parse_pom),
}


class DependencyAnalyzer(BaseAnalyzer):

    def analyze(self, repository_index) -> dict:

        ecosystems = {}

        for file in repository_index.files:

            parser_info = DEPENDENCY_FILES.get(
                file.relative_path.name.lower()
            )

            if parser_info is None:
                continue

            ecosystem, parser = parser_info

            file_path = (
                repository_index.root_path / file.relative_path
            )

            content = file_path.read_text(
                encoding="utf-8",
                errors="replace",
            )

            parsed_dependencies = parser(content)

            if ecosystem not in ecosystems:
                ecosystems[ecosystem] = {
                    "total": 0,
                    "dependencies": [],
                }

            for dependency in parsed_dependencies:

                dependency["source_file"] = (
                    file.relative_path.as_posix()
                )

                ecosystems[ecosystem]["dependencies"].append(
                    dependency
                )

                ecosystems[ecosystem]["total"] += 1

        total_dependencies = sum(
            ecosystem["total"]
            for ecosystem in ecosystems.values()
        )

        return {
            "total_dependencies": total_dependencies,
            "ecosystems": ecosystems,
        }

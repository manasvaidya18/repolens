
import sys
from pathlib import Path


class ImportResolver:

    def __init__(
        self,
        repository_index,
        declared_dependencies: set[str],
    ):
        self.repository_index = repository_index

        self.declared_dependencies = {
            name.lower().replace("_", "-")
            for name in declared_dependencies
        }

        self.stdlib_modules = sys.stdlib_module_names

        self.python_files = {
            file.relative_path.as_posix()
            for file in repository_index.files
            if file.extension == ".py"
        }

        self.import_roots = {Path(".")}

        for file in self.python_files:
            parent = Path(file).parent

            while parent != Path("."):
                self.import_roots.add(parent)
                parent = parent.parent

        self.repository_root = repository_index.root_path

    def resolve_absolute_module_result(
        self,
        module: str,
    ) -> dict:

        parts = module.split(".")

        for index in range(len(parts), 0, -1):

            module_parts = parts[:index]

            matches = set()

            for root in self.import_roots:

                relative_path = root / Path(*module_parts)

                module_file = relative_path.with_suffix(".py")

                if module_file.as_posix() in self.python_files:
                    matches.add(module_file.as_posix())

                package_file = relative_path / "__init__.py"

                if package_file.as_posix() in self.python_files:
                    matches.add(package_file.as_posix())

            if len(matches) == 1:
                return {
                    "status": "resolved",
                    "path": matches.pop(),
                }

            if len(matches) > 1:
                return {
                    "status": "ambiguous",
                    "path": None,
                }

        return {
            "status": "unresolved",
            "path": None,
        }

    def resolve_absolute_module(self, module: str) -> str | None:

        result = self.resolve_absolute_module_result(module)

        if result["status"] == "resolved":
            return result["path"]

        return None

    def resolve_relative_module(
        self,
        source_file: str,
        module: str | None,
        level: int,
    ) -> str | None:

        source_path = Path(source_file)

        package_parts = list(source_path.parent.parts)

        if level > len(package_parts):
            return None

        if level > 1:
            package_parts = package_parts[:-(level - 1)]

        if module:
            package_parts.extend(module.split("."))

        if not package_parts:
            return None

        target_module = ".".join(package_parts)

        if module is None:
            package_path = Path(*package_parts)

            package_file = package_path / "__init__.py"

            if package_file.as_posix() in self.python_files:
                return package_file.as_posix()

            if any(
                file.startswith(package_path.as_posix() + "/")
                for file in self.python_files
            ):
                return None

        return self.resolve_absolute_module(target_module)

    def resolve_package_import(
        self,
        source_file: str,
        symbol: str,
        level: int,
    ) -> str | None:

        source_path = Path(source_file)

        package_parts = list(source_path.parent.parts)

        if level > len(package_parts):
            return None

        if level > 1:
            package_parts = package_parts[:-(level - 1)]

        if not package_parts:
            return None

        target_parts = package_parts + symbol.split(".")
        target_module = ".".join(target_parts)

        return self.resolve_absolute_module(target_module)

    def classify_import(self, module: str) -> str:

        root_module = module.split(".")[0]

        if root_module in self.stdlib_modules:
            return "standard_library"

        package_name = root_module.lower().replace("_", "-")

        if package_name in self.declared_dependencies:
            return "external"

        return "unresolved"


from pathlib import Path

from analyzers.base import BaseAnalyzer
from analyzers.import_extractor import ImportExtractor
from analyzers.import_resolver import ImportResolver


class CodeDependencyAnalyzer(BaseAnalyzer):

    def analyze(
        self,
        repository_index,
        dependency_result: dict,
    ) -> dict:

        python_dependencies = {
            dependency["name"]
            for dependency in (
                dependency_result
                .get("ecosystems", {})
                .get("Python", {})
                .get("dependencies", [])
            )
            if dependency.get("name")
        }

        resolver = ImportResolver(
            repository_index,
            python_dependencies,
        )

        nodes = []
        edges = []
        standard_library_imports = []
        unresolved_imports = []
        ambiguous_imports = []
        external_nodes = set()

        python_files = [
            file
            for file in repository_index.files
            if file.extension == ".py"
        ]

        for file in python_files:

            source_file = file.relative_path.as_posix()

            nodes.append({
                "id": source_file,
                "type": "file",
                "language": "Python",
            })

            file_path = (
                repository_index.root_path / file.relative_path
            )

            try:
                source_code = file_path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )
            except OSError:
                continue

            imports = ImportExtractor.extract(source_code)

            for imported in imports:

                module = imported["module"]
                symbols = imported["symbols"]
                import_type = imported["import_type"]
                line = imported["line"]

                resolution = None

                # Direct imports
                if import_type == "direct":

                    resolution = (
                        resolver.resolve_absolute_module_result(module)
                    )

                    if resolution["status"] == "resolved":

                        edges.append({
                            "source": source_file,
                            "target": resolution["path"],
                            "type": "internal",
                            "import_type": import_type,
                            "module": module,
                            "symbols": symbols,
                            "line": line,
                        })
                        continue

                    if resolution["status"] == "ambiguous":

                        ambiguous_imports.append({
                            "source": source_file,
                            "module": module,
                            "symbols": symbols,
                            "import_type": import_type,
                            "line": line,
                            "reason": "ambiguous_internal_module",
                        })
                        continue

                # From imports
                else:

                    if import_type == "relative":

                        internal_target = (
                            resolver.resolve_relative_module(
                                source_file,
                                module,
                                imported["level"],
                            )
                        )

                    else:

                        resolution = (
                            resolver.resolve_absolute_module_result(module)
                        )

                        internal_target = (
                            resolution["path"]
                            if resolution["status"] == "resolved"
                            else None
                        )

                    # Resolve imported symbols as submodules
                    # when the base target is missing or is a package.
                    if (
                        not internal_target
                        or Path(internal_target).name == "__init__.py"
                    ):

                        resolved_submodules = []
                        ambiguous_submodule = False

                        for symbol in symbols:

                            if (
                                internal_target
                                and Path(internal_target).name == "__init__.py"
                            ):

                                package_path = Path(internal_target).parent

                                module_path = (
                                    package_path / Path(*symbol.split("."))
                                )

                                module_file = module_path.with_suffix(".py")
                                package_file = module_path / "__init__.py"

                                if (
                                    module_file.as_posix()
                                    in resolver.python_files
                                ):
                                    target = module_file.as_posix()

                                elif (
                                    package_file.as_posix()
                                    in resolver.python_files
                                ):
                                    target = package_file.as_posix()

                                else:
                                    target = None

                            elif import_type == "relative":

                                target = resolver.resolve_package_import(
                                    source_file,
                                    symbol,
                                    imported["level"],
                                )

                            else:

                                submodule_result = (
                                    resolver.resolve_absolute_module_result(
                                        f"{module}.{symbol}"
                                    )
                                )

                                if submodule_result["status"] == "ambiguous":

                                    ambiguous_imports.append({
                                        "source": source_file,
                                        "module": module,
                                        "symbols": [symbol],
                                        "import_type": import_type,
                                        "line": line,
                                        "reason": "ambiguous_internal_module",
                                    })

                                    ambiguous_submodule = True
                                    continue

                                target = (
                                    submodule_result["path"]
                                    if submodule_result["status"] == "resolved"
                                    else None
                                )

                            if target:

                                resolved_submodules.append(target)

                                edges.append({
                                    "source": source_file,
                                    "target": target,
                                    "type": "internal",
                                    "import_type": import_type,
                                    "module": module,
                                    "symbols": [symbol],
                                    "line": line,
                                })

                        if ambiguous_submodule:
                            continue

                        if resolved_submodules:
                            continue

                    if internal_target:

                        edges.append({
                            "source": source_file,
                            "target": internal_target,
                            "type": "internal",
                            "import_type": import_type,
                            "module": module,
                            "symbols": symbols,
                            "line": line,
                        })
                        continue

                    # Handle ambiguous absolute from imports.
                    if (
                        import_type != "relative"
                        and resolution
                        and resolution["status"] == "ambiguous"
                    ):

                        ambiguous_imports.append({
                            "source": source_file,
                            "module": module,
                            "symbols": symbols,
                            "import_type": import_type,
                            "line": line,
                            "reason": "ambiguous_internal_module",
                        })
                        continue

                # Relative imports that cannot be resolved
                if import_type == "relative":

                    unresolved_imports.append({
                        "source": source_file,
                        "module": module,
                        "symbols": symbols,
                        "import_type": import_type,
                        "line": line,
                        "reason": "internal_module_not_resolved",
                    })
                    continue

                # Classify absolute imports
                classification = resolver.classify_import(module)

                if classification == "standard_library":

                    standard_library_imports.append({
                        "source": source_file,
                        "module": module,
                        "symbols": symbols,
                        "import_type": import_type,
                        "line": line,
                    })
                    continue

                if classification == "external":

                    package_name = module.split(".")[0]

                    node_id = f"external:{package_name}"

                    if node_id not in external_nodes:

                        external_nodes.add(node_id)

                        nodes.append({
                            "id": node_id,
                            "type": "external",
                            "package": package_name,
                        })

                    edges.append({
                        "source": source_file,
                        "target": node_id,
                        "type": "external",
                        "import_type": import_type,
                        "module": module,
                        "symbols": symbols,
                        "line": line,
                    })
                    continue

                unresolved_imports.append({
                    "source": source_file,
                    "module": module,
                    "symbols": symbols,
                    "import_type": import_type,
                    "line": line,
                    "reason": "dependency_not_declared_or_resolved",
                })

        return {
            "total_files": len(python_files),
            "total_edges": len(edges),
            "nodes": nodes,
            "edges": edges,
            "standard_library_imports": standard_library_imports,
            "ambiguous_imports": ambiguous_imports,
            "unresolved_imports": unresolved_imports,
        }

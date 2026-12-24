
import tomllib

from packaging.requirements import Requirement, InvalidRequirement


def parse_pyproject(content: str) -> list[dict]:

    dependencies = []

    try:
        data = tomllib.loads(content)
    except tomllib.TOMLDecodeError:
        return dependencies

    project = data.get("project", {})

    # Production dependencies
    for dependency in project.get("dependencies", []):

        try:
            requirement = Requirement(dependency)
        except InvalidRequirement:
            continue

        dependencies.append({
            "name": requirement.name,
            "version": str(requirement.specifier) or None,
            "type": "production",
        })

    # Optional dependency groups
    optional_dependencies = project.get(
        "optional-dependencies", {}
    )

    for group, packages in optional_dependencies.items():

        for dependency in packages:

            try:
                requirement = Requirement(dependency)
            except InvalidRequirement:
                continue

            dependencies.append({
                "name": requirement.name,
                "version": str(requirement.specifier) or None,
                "type": f"optional:{group}",
            })

    return dependencies

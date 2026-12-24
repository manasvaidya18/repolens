
from packaging.requirements import Requirement
from packaging.requirements import InvalidRequirement


def parse_requirements(content: str) -> list[dict]:

    dependencies = []

    for line in content.splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        # Skip pip-specific options for now
        if line.startswith("-"):
            continue

        try:
            requirement = Requirement(line)

        except InvalidRequirement:
            continue

        dependency = {
            "name": requirement.name,
            "version": str(requirement.specifier) or None,
            "type": "production",
        }

        if requirement.extras:
            dependency["extras"] = sorted(requirement.extras)

        if requirement.marker:
            dependency["marker"] = str(requirement.marker)

        if requirement.url:
            dependency["url"] = requirement.url

        dependencies.append(dependency)

    return dependencies


import json


DEPENDENCY_TYPES = {
    "dependencies": "production",
    "devDependencies": "development",
    "optionalDependencies": "optional",
    "peerDependencies": "peer",
}


def parse_package_json(content: str) -> list[dict]:

    dependencies = []

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return dependencies

    if not isinstance(data, dict):
        return dependencies

    for section, dependency_type in DEPENDENCY_TYPES.items():

        packages = data.get(section, {})

        if not isinstance(packages, dict):
            continue

        for name, version in packages.items():

            dependencies.append({
                "name": name,
                "version": version,
                "type": dependency_type,
            })

    return dependencies


import tomllib


def parse_pipfile(content: str) -> list[dict]:

    data = tomllib.loads(content)

    dependencies = []

    sections = {
        "packages": "production",
        "dev-packages": "development",
    }

    for section, dependency_type in sections.items():

        packages = data.get(section, {})

        for name, details in packages.items():

            if isinstance(details, dict):
                version = details.get("version", "*")
            else:
                version = details

            dependencies.append({
                "name": name,
                "version": str(version),
                "type": dependency_type,
            })

    return dependencies


import xml.etree.ElementTree as ET


MAVEN_NAMESPACE = {
    "m": "http://maven.apache.org/POM/4.0.0"
}


def parse_pom(content: str) -> list[dict]:

    dependencies = []

    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return dependencies

    dependency_elements = root.findall(
        "m:dependencies/m:dependency",
        MAVEN_NAMESPACE,
    )

    profile_dependencies = root.findall(
        "m:profiles/m:profile/m:dependencies/m:dependency",
        MAVEN_NAMESPACE,
    )

    dependency_elements.extend(profile_dependencies)

    scope_types = {
        "compile": "production",
        "runtime": "production",
        "provided": "provided",
        "test": "development",
        "system": "system",
    }

    for dependency in dependency_elements:

        group_id = dependency.findtext(
            "m:groupId", namespaces=MAVEN_NAMESPACE
        )

        artifact_id = dependency.findtext(
            "m:artifactId", namespaces=MAVEN_NAMESPACE
        )

        version = dependency.findtext(
            "m:version", namespaces=MAVEN_NAMESPACE
        )

        scope = dependency.findtext(
            "m:scope",
            default="compile",
            namespaces=MAVEN_NAMESPACE,
        )

        if not group_id or not artifact_id:
            continue

        dependencies.append({
            "name": f"{group_id}:{artifact_id}",
            "version": version,
            "type": scope_types.get(scope, scope),
        })

    return dependencies

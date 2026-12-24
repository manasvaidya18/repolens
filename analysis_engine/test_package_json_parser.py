
from analyzers.package_json_parser import parse_package_json


def test_package_json_parser():

    content = """
{
    "name": "my-frontend",
    "dependencies": {
        "react": "^19.0.0",
        "axios": "^1.7.0"
    },
    "devDependencies": {
        "vite": "^6.0.0",
        "eslint": "^9.0.0"
    },
    "optionalDependencies": {
        "sharp": "^0.33.0"
    },
    "peerDependencies": {
        "typescript": "^5.0.0"
    }
}
"""

    result = parse_package_json(content)

    print(result)

    assert len(result) == 6

    assert result[0]["name"] == "react"
    assert result[0]["version"] == "^19.0.0"
    assert result[0]["type"] == "production"

    assert result[2]["name"] == "vite"
    assert result[2]["type"] == "development"

    assert result[4]["name"] == "sharp"
    assert result[4]["type"] == "optional"

    assert result[5]["name"] == "typescript"
    assert result[5]["type"] == "peer"

    print("All tests passed!")


if __name__ == "__main__":
    test_package_json_parser()

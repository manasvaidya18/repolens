
from analyzers.pyproject_parser import parse_pyproject


def test_pyproject_parser():

    content = """
[project]
name = "my-backend"

dependencies = [
    "django>=5.0",
    "requests>=2.31"
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "black>=24.0"
]

test = [
    "coverage>=7.0"
]
"""

    result = parse_pyproject(content)

    print(result)

    assert len(result) == 5

    assert result[0]["name"] == "django"
    assert result[0]["version"] == ">=5.0"
    assert result[0]["type"] == "production"

    assert result[1]["name"] == "requests"

    assert result[2]["name"] == "pytest"
    assert result[2]["type"] == "optional:dev"

    assert result[3]["name"] == "black"
    assert result[3]["type"] == "optional:dev"

    assert result[4]["name"] == "coverage"
    assert result[4]["type"] == "optional:test"

    print("All tests passed!")


if __name__ == "__main__":
    test_pyproject_parser()

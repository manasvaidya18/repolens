
from analyzers.requirements_parser import parse_requirements


def test_requirements_parser():

    content = """
django==5.2.15
fastapi>=0.100
requests
celery~=5.4
psycopg[binary]>=3.2
uvicorn>=0.30; python_version >= "3.10"
"""

    result = parse_requirements(content)

    print(result)

    assert len(result) == 6

    assert result[0]["name"] == "django"
    assert result[0]["version"] == "==5.2.15"

    assert result[1]["version"] == ">=0.100"

    assert result[2]["name"] == "requests"
    assert result[2]["version"] is None

    assert result[4]["name"] == "psycopg"
    assert result[4]["extras"] == ["binary"]

    assert result[5]["name"] == "uvicorn"
    assert result[5]["version"] == ">=0.30"
    assert "python_version" in result[5]["marker"]

    print("All tests passed!")


if __name__ == "__main__":
    test_requirements_parser()

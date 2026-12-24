
from analyzers.pom_parser import parse_pom


def test_pom_parser():

    content = """
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <dependencies>
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-core</artifactId>
            <version>6.2.0</version>
        </dependency>

        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <version>42.7.0</version>
            <scope>runtime</scope>
        </dependency>

        <dependency>
            <groupId>junit</groupId>
            <artifactId>junit</artifactId>
            <version>5.11.0</version>
            <scope>test</scope>
        </dependency>
    </dependencies>
</project>
"""

    result = parse_pom(content)

    print(result)

    assert len(result) == 3

    assert result[0]["name"] == "org.springframework:spring-core"
    assert result[0]["version"] == "6.2.0"
    assert result[0]["type"] == "production"

    assert result[1]["type"] == "production"
    assert result[2]["type"] == "development"

    print("All tests passed!")


if __name__ == "__main__":
    test_pom_parser()

import ast


class ImportExtractor:

    @classmethod
    def extract(cls, source_code: str) -> list[dict]:

        imports = []

        try:
            tree = ast.parse(source_code)
        except SyntaxError:
            return imports

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for alias in node.names:
                    imports.append({
                        "module": alias.name,
                        "symbols": [],
                        "import_type": "direct",
                        "line": node.lineno,
                    })

            elif isinstance(node, ast.ImportFrom):

                symbols = [
                    alias.name
                    for alias in node.names
                ]

                imports.append({
                    "module": node.module,
                    "symbols": symbols,
                    "level": node.level,
                    "import_type": (
                        "relative" if node.level > 0 else "from"
                    ),
                    "line": node.lineno,
                })

        return imports
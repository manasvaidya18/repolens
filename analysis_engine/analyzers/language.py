
from collections import defaultdict
from typing import Any

from .base import BaseAnalyzer
from indexing.models import RepositoryIndex


LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".h": "C++",
    ".hpp": "C++",
    ".c": "C",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".json": "JSON",
    ".xml": "XML",
    ".sql": "SQL",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".sh": "Shell",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".md": "Markdown",
}


class LanguageAnalyzer(BaseAnalyzer):

    def analyze(
        self,
        repository_index: RepositoryIndex,
    ) -> dict[str, Any]:

        languages = defaultdict(
            lambda: {
                "files": 0,
                "size_bytes": 0,
            }
        )

        for file in repository_index.files:

            language = LANGUAGE_MAP.get(
                file.extension.lower(),
                "Other",
            )

            languages[language]["files"] += 1
            languages[language]["size_bytes"] += file.size_bytes

        for language in languages.values():

            if repository_index.total_size_bytes:
                language["percentage"] = round(
                    language["size_bytes"]
                    / repository_index.total_size_bytes * 100,
                    2,
                )
            else:
                language["percentage"] = 0.0

        return {
            "languages": dict(languages),
        }


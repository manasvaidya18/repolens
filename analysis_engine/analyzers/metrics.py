
from collections import defaultdict
from typing import Any

from .base import BaseAnalyzer
from indexing.models import RepositoryIndex


class MetricsAnalyzer(BaseAnalyzer):

    def analyze(
        self,
        repository_index: RepositoryIndex,
    ) -> dict[str, Any]:

        extensions = defaultdict(
            lambda: {
                "files": 0,
                "size_bytes": 0,
            }
        )

        for file in repository_index.files:

            extension = file.extension or "no_extension"

            extensions[extension]["files"] += 1
            extensions[extension]["size_bytes"] += file.size_bytes

        return {
            "total_files": repository_index.total_files,
            "total_size_bytes": repository_index.total_size_bytes,
            "extensions": dict(extensions),
        }

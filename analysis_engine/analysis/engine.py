
from indexing.models import RepositoryIndex

from analyzers.base import BaseAnalyzer
from analyzers.metrics import MetricsAnalyzer
from analyzers.language import LanguageAnalyzer
from analyzers.code_structure import CodeStructureAnalyzer
from analyzers.dependency import DependencyAnalyzer
class AnalysisEngine:

    def __init__(self):
        self.analyzers: list[BaseAnalyzer] = [
            MetricsAnalyzer(),
            CodeStructureAnalyzer(),
            LanguageAnalyzer(),
            DependencyAnalyzer(),
        ]

    def analyze(
        self,
        repository_index: RepositoryIndex,
    ) -> dict:

        results = {}

        for analyzer in self.analyzers:

            analyzer_name = analyzer.__class__.__name__

            results[analyzer_name] = analyzer.analyze(
                repository_index
            )

        return results

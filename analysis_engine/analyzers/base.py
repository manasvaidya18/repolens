
from abc import ABC, abstractmethod
from typing import Any

from indexing.models import RepositoryIndex


class BaseAnalyzer(ABC):

    @abstractmethod
    def analyze(
        self,
        repository_index: RepositoryIndex,
    ) -> dict[str, Any]:
        pass

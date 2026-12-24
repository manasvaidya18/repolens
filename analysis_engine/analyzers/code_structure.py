
import io
import tokenize

from pathlib import Path
from typing import Any

from analyzers.base import BaseAnalyzer
from indexing.models import RepositoryIndex


class CodeStructureAnalyzer(BaseAnalyzer):

    def analyze(
        self,
        repository_index: RepositoryIndex,
    ) -> dict[str, Any]:

        total_lines = 0
        code_lines = 0
        comment_lines = 0
        blank_lines = 0

        for file in repository_index.files:

            if file.extension != ".py":
                continue

            file_path = repository_index.root_path / file.relative_path

            source = file_path.read_text(
                encoding="utf-8",
                errors="replace",
            )

            lines = source.splitlines()
            total_lines += len(lines)

            comment_line_numbers = set()
            code_line_numbers = set()

            tokens = tokenize.generate_tokens(
                io.StringIO(source).readline
            )

            for token in tokens:

                if token.type == tokenize.COMMENT:
                    comment_line_numbers.add(token.start[0])

                elif token.type not in (
                    tokenize.NL,
                    tokenize.NEWLINE,
                    tokenize.INDENT,
                    tokenize.DEDENT,
                    tokenize.ENDMARKER,
                ):
                    for line_number in range(
                        token.start[0],
                        token.end[0] + 1,
                    ):
                        code_line_numbers.add(line_number)

            for line_number, line in enumerate(lines, start=1):

                if not line.strip():
                    blank_lines += 1

                elif line_number in code_line_numbers:
                    code_lines += 1

                elif line_number in comment_line_numbers:
                    comment_lines += 1

        return {
            "total_lines": total_lines,
            "code_lines": code_lines,
            "comment_lines": comment_lines,
            "blank_lines": blank_lines,
        }

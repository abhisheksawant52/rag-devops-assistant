"""Loading of markdown runbooks from disk."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from devops_assistant.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class RunbookDocument:
    """A single runbook document loaded from disk.

    Attributes:
        path: Filesystem path the document was loaded from.
        title: Best-effort title, derived from the first heading or filename.
        content: Full markdown content of the runbook.
    """

    path: str
    title: str
    content: str


class RunbookLoader:
    """Loads markdown runbooks from a directory.

    Args:
        runbooks_path: Directory containing ``*.md`` runbook files.
    """

    def __init__(self, runbooks_path: str) -> None:
        self.runbooks_path = Path(runbooks_path)

    def load_all(self) -> list[RunbookDocument]:
        """Load every markdown runbook found under ``runbooks_path``.

        Returns:
            A list of :class:`RunbookDocument`, sorted by path. Returns an
            empty list if the directory does not exist.
        """
        if not self.runbooks_path.exists():
            logger.warning("Runbooks path does not exist: %s", self.runbooks_path)
            return []

        documents: list[RunbookDocument] = []
        for md_path in sorted(self.runbooks_path.rglob("*.md")):
            content = md_path.read_text(encoding="utf-8")
            documents.append(
                RunbookDocument(
                    path=str(md_path),
                    title=self._extract_title(content, md_path),
                    content=content,
                )
            )
        logger.info("Loaded %d runbook(s) from %s", len(documents), self.runbooks_path)
        return documents

    @staticmethod
    def _extract_title(content: str, path: Path) -> str:
        """Derive a human-readable title from the first markdown heading."""
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                return stripped.lstrip("#").strip()
        return path.stem.replace("-", " ").replace("_", " ").title()

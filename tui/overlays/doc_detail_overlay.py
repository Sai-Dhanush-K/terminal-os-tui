"""Doc detail modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Static


class DocDetailOverlay(ModalScreen[None]):
    """Read-only popup for selected doc details."""

    BINDINGS = [Binding("escape", "close", "Close")]

    def __init__(self, doc: dict[str, object] | None = None) -> None:
        super().__init__()
        self.doc_data = doc or {}

    def compose(self) -> ComposeResult:
        title = str(self.doc_data.get("title", "Untitled doc"))
        content = str(self.doc_data.get("content", "No content"))
        folder = str(self.doc_data.get("folder", "root"))
        created_at = str(self.doc_data.get("created_at", "n/a"))
        updated_at = str(self.doc_data.get("updated_at", "n/a"))
        author = str(self.doc_data.get("author", "unknown"))

        body = (
            f"title       {title}\n"
            f"folder      {folder}\n"
            f"author      {author}\n"
            f"created_at  {created_at}\n"
            f"updated_at  {updated_at}\n\n"
            f"content\n{content[:500]}\n"
            + ("...(truncated)" if len(content) > 500 else "")
            + "\n\n"
            "Esc: close"
        )

        yield Vertical(
            Static("Doc Detail"),
            Static(body),
            id="doc-detail-card",
        )

    def action_close(self) -> None:
        self.dismiss(None)

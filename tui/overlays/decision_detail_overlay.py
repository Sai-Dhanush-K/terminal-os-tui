"""Decision detail modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Static


class DecisionDetailOverlay(ModalScreen[None]):
    """Read-only popup for selected decision details."""

    BINDINGS = [Binding("escape", "close", "Close")]

    def __init__(self, decision: dict[str, object] | None = None) -> None:
        super().__init__()
        self.decision_data = decision or {}

    def compose(self) -> ComposeResult:
        title = str(self.decision_data.get("title", "Untitled decision"))
        content = str(self.decision_data.get("content", "No content"))
        created_at = str(self.decision_data.get("created_at", "n/a"))
        created_by = str(self.decision_data.get("created_by", "unknown"))
        status = str(self.decision_data.get("status", "open"))
        mentions_count = str(self.decision_data.get("mention_count", 0))

        body = (
            f"title       {title}\n"
            f"status      {status}\n"
            f"created_by  {created_by}\n"
            f"created_at  {created_at}\n"
            f"mentions    {mentions_count}\n\n"
            f"content\n{content}\n\n"
            "Esc: close"
        )

        yield Vertical(
            Static("Decision Detail"),
            Static(body),
            id="decision-detail-card",
        )

    def action_close(self) -> None:
        self.dismiss(None)

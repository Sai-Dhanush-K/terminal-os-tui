"""Task detail modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Static


class TaskDetailOverlay(ModalScreen[None]):
    """Read-only popup for selected task details."""

    BINDINGS = [Binding("escape", "close", "Close")]

    def __init__(self, task: dict[str, object] | None = None) -> None:
        super().__init__()
        self.task_data = task or {}

    def compose(self) -> ComposeResult:
        title = str(self.task_data.get("title", "Untitled task"))
        status = str(self.task_data.get("status", "todo"))
        priority = str(self.task_data.get("priority", "n/a"))
        description = str(self.task_data.get("description", "No description"))
        due_date = str(self.task_data.get("due_date", "n/a"))
        subtask_count = str(self.task_data.get("subtask_count", "n/a"))
        comment_count = str(self.task_data.get("comment_count", "n/a"))
        blocker_count = str(self.task_data.get("blocker_count", "n/a"))
        subtasks_preview = self.task_data.get("subtasks_preview", [])
        comments_preview = self.task_data.get("comments_preview", [])
        if not isinstance(subtasks_preview, list):
            subtasks_preview = []
        if not isinstance(comments_preview, list):
            comments_preview = []

        subtasks_block = "\n".join(f"- {str(item)[:80]}" for item in subtasks_preview) or "- none"
        comments_block = "\n".join(f"- {str(item)[:80]}" for item in comments_preview) or "- none"

        body = (
            f"title      {title}\n"
            f"status     {status}\n"
            f"priority   {priority}\n"
            f"due_date   {due_date}\n\n"
            f"subtasks   {subtask_count}\n"
            f"comments   {comment_count}\n"
            f"blockers   {blocker_count}\n\n"
            f"description\n{description}\n\n"
            f"subtasks\n{subtasks_block}\n\n"
            f"comments\n{comments_block}\n\n"
            "Esc: close"
        )

        yield Vertical(
            Static("Task Detail"),
            Static(body),
            id="task-detail-card",
        )

    def action_close(self) -> None:
        self.dismiss(None)

"""Task creation modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static


class TaskCreateOverlay(ModalScreen[dict[str, str] | None]):
    """Collect task fields and return payload to caller on submit."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("enter", "submit", "Submit"),
        Binding("tab", "next_field", "Next Field"),
        Binding("shift+tab", "previous_field", "Previous Field"),
    ]

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("New Task"),
            Static("title"),
            Input(placeholder="Fix login timeout bug", id="task-title"),
            Static("description"),
            Input(placeholder="Optional details", id="task-description"),
            Static("priority (low|medium|high|critical)"),
            Input(placeholder="medium", id="task-priority"),
            Static("due_date (optional ISO datetime)"),
            Input(placeholder="2026-04-20T10:00:00Z", id="task-due-date"),
            Button("Create Task", id="task-create-submit", variant="primary"),
            Button("Cancel", id="task-create-cancel", variant="default"),
            Static("Tab: next field · Enter: submit · Esc: cancel"),
            id="task-create-card",
        )

    def on_mount(self) -> None:
        self.query_one("#task-title", Input).focus()

    def action_next_field(self) -> None:
        self.focus_next()

    def action_previous_field(self) -> None:
        self.focus_previous()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "task-create-submit":
            self.action_submit()
        elif event.button.id == "task-create-cancel":
            self.action_cancel()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id in {"task-title", "task-description", "task-priority", "task-due-date"}:
            self.action_submit()

    def action_submit(self) -> None:
        title = self.query_one("#task-title", Input).value.strip()
        description = self.query_one("#task-description", Input).value.strip()
        priority = self.query_one("#task-priority", Input).value.strip().lower()
        due_date = self.query_one("#task-due-date", Input).value.strip()

        if not title:
            return

        payload = {
            "title": title,
            "description": description,
            "priority": priority,
            "due_date": due_date,
        }
        self.dismiss(payload)

    def action_cancel(self) -> None:
        self.dismiss(None)

"""Decision creation modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static, TextArea


class DecisionCreateOverlay(ModalScreen[dict[str, str] | None]):
    """Collect decision fields and return payload to caller on submit."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("ctrl+enter", "submit", "Submit"),
        Binding("tab", "next_field", "Next Field"),
        Binding("shift+tab", "previous_field", "Previous Field"),
    ]

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("New Decision"),
            Static("title (required)"),
            Input(placeholder="e.g., Adopt DRF for API", id="decision-title"),
            Static("content (required) - press Tab or Ctrl+Enter when done"),
            TextArea(id="decision-content"),
            Vertical(
                Button("Create Decision", id="decision-create-submit", variant="primary"),
                Button("Cancel", id="decision-create-cancel", variant="default"),
                id="decision-create-buttons",
            ),
            Static("Tab: next field · Ctrl+Enter: submit · Esc: cancel"),
            id="decision-create-card",
        )

    def on_mount(self) -> None:
        self.query_one("#decision-title", Input).focus()

    def action_next_field(self) -> None:
        self.focus_next()

    def action_previous_field(self) -> None:
        self.focus_previous()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "decision-create-submit":
            self.action_submit()
        elif event.button.id == "decision-create-cancel":
            self.action_cancel()

    def action_submit(self) -> None:
        title = self.query_one("#decision-title", Input).value.strip()
        content = self.query_one("#decision-content", TextArea).text.strip()

        if not title or not content:
            return

        payload = {
            "title": title,
            "content": content,
        }
        self.dismiss(payload)

    def action_cancel(self) -> None:
        self.dismiss(None)

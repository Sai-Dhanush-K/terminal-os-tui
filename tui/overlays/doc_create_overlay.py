"""Doc creation modal overlay."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static, TextArea


class DocCreateOverlay(ModalScreen[dict[str, str] | None]):
    """Collect doc fields and return payload to caller on submit."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("ctrl+enter", "submit", "Submit"),
        Binding("tab", "next_field", "Next Field"),
        Binding("shift+tab", "previous_field", "Previous Field"),
    ]

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("New Doc"),
            Static("title (required)"),
            Input(placeholder="e.g., Architecture ADR", id="doc-title"),
            Static("folder (optional)"),
            Input(placeholder="e.g., engineering", id="doc-folder"),
            Static("content (required) - press Tab or Ctrl+Enter when done"),
            TextArea(id="doc-content"),
            Static("tags (comma-separated, optional)"),
            Input(placeholder="e.g., adr,backend", id="doc-tags"),
            Vertical(
                Button("Create Doc", id="doc-create-submit", variant="primary"),
                Button("Cancel", id="doc-create-cancel", variant="default"),
                id="doc-create-buttons",
            ),
            Static("Tab: next field · Ctrl+Enter: submit · Esc: cancel"),
            id="doc-create-card",
        )

    def on_mount(self) -> None:
        self.query_one("#doc-title", Input).focus()

    def action_next_field(self) -> None:
        self.focus_next()

    def action_previous_field(self) -> None:
        self.focus_previous()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "doc-create-submit":
            self.action_submit()
        elif event.button.id == "doc-create-cancel":
            self.action_cancel()

    def action_submit(self) -> None:
        title = self.query_one("#doc-title", Input).value.strip()
        content = self.query_one("#doc-content", TextArea).text.strip()
        folder = self.query_one("#doc-folder", Input).value.strip()
        tags_str = self.query_one("#doc-tags", Input).value.strip()
        tags = [t.strip() for t in tags_str.split(",") if t.strip()] if tags_str else []

        if not title or not content:
            return

        payload = {
            "title": title,
            "content": content,
        }
        if folder:
            payload["folder"] = folder
        if tags:
            payload["tags"] = ",".join(tags)

        self.dismiss(payload)

    def action_cancel(self) -> None:
        self.dismiss(None)

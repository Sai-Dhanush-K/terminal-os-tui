"""Focus edit overlay for keyboard-driven daily focus submission."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static


class FocusEditOverlay(ModalScreen[str | None]):
    """Collect focus text and return it to the calling screen."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("enter", "submit", "Submit"),
    ]

    def __init__(self, initial_text: str = "") -> None:
        super().__init__()
        self.initial_text = initial_text

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("Set your focus for today"),
            Input(value=self.initial_text, placeholder="What are you focusing on today?", id="focus-input"),
            Button("Save Focus", id="focus-save", variant="primary"),
            Button("Cancel", id="focus-cancel", variant="default"),
            Static("Enter: save · Esc: cancel"),
            id="focus-edit-card",
        )

    def on_mount(self) -> None:
        self.query_one("#focus-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "focus-input":
            self.action_submit()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "focus-save":
            self.action_submit()
        elif event.button.id == "focus-cancel":
            self.action_cancel()

    def action_submit(self) -> None:
        content = self.query_one("#focus-input", Input).value.strip()
        if not content:
            return
        self.dismiss(content)

    def action_cancel(self) -> None:
        self.dismiss(None)

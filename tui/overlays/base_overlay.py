"""Base modal overlay scaffold.

All overlays inherit from `ModalScreen` so they appear above the current screen.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.widgets import Static


class BaseOverlay(ModalScreen[None]):
    """Reusable modal overlay placeholder.

Overlay behavior:
    - Opened via `app.push_screen(...)`
    - Closed via `self.dismiss(...)`
    - Underlying screen remains intact and resumes when overlay closes
    """

    TITLE = "Overlay"
    BODY_TEXT = "Overlay placeholder."

    def compose(self) -> ComposeResult:
        yield Static(f"{self.TITLE}\n{self.BODY_TEXT}")

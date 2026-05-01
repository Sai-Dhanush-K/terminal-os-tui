"""AI pane overlay placeholder.

The navigation spec treats AI as an overlay, not a screen.
This placeholder keeps the architecture ready without connecting any backend.
"""

from textual.app import Binding

from tui.overlays.base_overlay import BaseOverlay


class AIPaneOverlay(BaseOverlay):
    TITLE = "AI Ghost"
    BODY_TEXT = (
        "Context-aware AI pane placeholder.\n"
        "\n"
        "This overlay is intentionally read-only for the shell stage.\n"
        "Future actions will require explicit confirmation.\n"
        "\n"
        "Esc closes this overlay."
    )
    BINDINGS = [Binding("escape", "close", "Close")]

    def action_close(self) -> None:
        self.dismiss(None)

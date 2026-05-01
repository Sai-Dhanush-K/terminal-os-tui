"""Command palette overlay placeholder."""

from textual.app import Binding

from tui.overlays.base_overlay import BaseOverlay


class CommandPaletteOverlay(BaseOverlay):
    TITLE = "Command Palette"
    BODY_TEXT = (
        "- Situation\n"
        "- Chat\n"
        "- Tasks\n"
        "- Decisions\n"
        "- Focus\n"
        "- Docs\n"
        "- Workspace Context\n"
        "- People\n"
        "- New Task\n"
        "- New Decision\n"
        "- Set Focus\n"
        "\n"
        "Fuzzy filter placeholder. Enter selects, Esc dismisses."
    )
    BINDINGS = [Binding("escape", "close", "Close")]

    def action_close(self) -> None:
        self.dismiss(None)

"""Tab navigation shell widget.

This widget is intentionally simple and read-only for now.
Screens supply `active_tab` and the shell renders a highlighted label row.
"""

from __future__ import annotations

from textual.reactive import reactive
from textual.widget import Widget
from rich.text import Text

from tui.state.app_state import TAB_ORDER


TAB_KEYS = {
    "situation": "h",
    "chat": "c",
    "tasks": "t",
    "decisions": "d",
    "focus": "f",
    "docs": "D",
    "config": "g",
    "workspace": "w",
    "people": "p",
}


class TabShell(Widget):
    """Displays the top tab strip for all module screens.

    Reactive update note:
    - `active_tab` is declared as reactive.
    - When it changes, Textual automatically re-renders this widget.
    - This keeps the visual highlight in sync without manual redraw calls.
    """

    active_tab: reactive[str] = reactive("situation")

    def __init__(self, active_tab: str = "situation") -> None:
        super().__init__()
        self.active_tab = active_tab

    def render(self) -> str:
        parts: list[str] = []
        for tab_id in TAB_ORDER:
            label = tab_id.capitalize()
            key_hint = TAB_KEYS.get(tab_id, "?")
            if tab_id == self.active_tab:
                parts.append(f"[black on #fbbf24] {label} [/] [#fbbf24]<leader>{key_hint}[/]")
            else:
                parts.append(f"[dim]{label}[/] [#7dd3fc]<leader>{key_hint}[/]")
        return Text.from_markup("  ".join(parts))

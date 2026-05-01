"""Shared top and bottom chrome for all module screens.

The design docs define consistent global chrome:
- Top bar: mode + workspace + screen context + app brand
- Bottom bar: context-aware key hints
"""

from __future__ import annotations

from textual.reactive import reactive
from textual.widget import Widget
from rich.text import Text


class TopChrome(Widget):
    """One-line top bar shown on every screen.

    Reactive update note:
    - `mode` is reactive, so leader/insert mode updates render automatically.
    - `screen_label` can be changed by screen implementations as needed.
    """

    mode: reactive[str] = reactive("NORMAL")
    workspace: reactive[str] = reactive("#engineering-ops")
    screen_label: reactive[str] = reactive("situation")
    backend_status: reactive[str] = reactive("API: connecting...")
    user_label: reactive[str] = reactive("guest")

    def __init__(
        self,
        mode: str,
        screen_label: str,
        workspace: str = "#engineering-ops",
        backend_status: str = "API: connecting...",
        user_label: str = "guest",
    ) -> None:
        super().__init__()
        self.mode = mode
        self.workspace = workspace
        self.screen_label = screen_label
        self.backend_status = backend_status
        self.user_label = user_label

    def render(self) -> Text:
        text = Text()
        text.append(f"{self.mode:<8} ", style="bold #fbbf24")
        text.append(f"{self.workspace:<28} ", style="#67e8f9")
        text.append(f"{self.backend_status:<22} ", style="bold #a7f3d0")
        text.append(f"@{self.user_label:<12} ", style="bold #c084fc")
        text.append(f"[{self.screen_label}]", style="#f8fafc")
        text.append(" ◆ Terminal OS", style="dim")
        return text


class StatusChrome(Widget):
    """One-line bottom bar with key hints.

    This is a placeholder implementation; each screen can pass different hints
    to communicate context-specific actions while keeping consistent layout.
    """

    hints: reactive[str] = reactive("space:leader  ctrl+k:palette  ctrl+a:ai  q:quit")

    def __init__(self, hints: str) -> None:
        super().__init__()
        self.hints = hints

    def render(self) -> Text:
        return Text(self.hints, style="dim")

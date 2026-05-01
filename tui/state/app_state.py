"""Central app state for frontend shell behavior.

This intentionally stays lightweight and local while APIs are not integrated.
"""

from __future__ import annotations

from dataclasses import dataclass, field


TAB_ORDER = [
    "situation",
    "chat",
    "tasks",
    "decisions",
    "focus",
    "docs",
    "config",
    "workspace",
    "people",
]


@dataclass
class AppState:
    """App-level state container.

    Fields are plain Python values for now. As we scale, these can be bridged
    into reactive widgets or dedicated state controllers.
    """

    active_tab: str = "situation"
    leader_mode: bool = False
    mode: str = "NORMAL"
    status_message: str = "Ready"
    backend_base_url: str = "http://127.0.0.1:8000"
    backend_online: bool = False
    backend_authenticated: bool = False
    backend_status: str = "API: connecting..."
    workspace_name: str = "#engineering-ops"
    user_label: str = "guest"
    screen_history: list[str] = field(default_factory=list)

    def next_tab(self) -> str:
        """Cycle to the next tab in fixed top-level order."""

        idx = TAB_ORDER.index(self.active_tab)
        self.active_tab = TAB_ORDER[(idx + 1) % len(TAB_ORDER)]
        return self.active_tab

    def previous_tab(self) -> str:
        """Cycle to the previous tab in fixed top-level order."""

        idx = TAB_ORDER.index(self.active_tab)
        self.active_tab = TAB_ORDER[(idx - 1) % len(TAB_ORDER)]
        return self.active_tab

    def push_history(self, tab_id: str) -> None:
        """Track screen navigation for `Esc` back behavior.

        We only append when the target differs from current tail to avoid
        accidental duplicate entries from repeated commands.
        """

        if self.screen_history and self.screen_history[-1] == tab_id:
            return
        self.screen_history.append(tab_id)

    def pop_history(self) -> str | None:
        """Pop the most recent prior screen, if any."""

        if not self.screen_history:
            return None
        return self.screen_history.pop()

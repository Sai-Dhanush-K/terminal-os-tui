"""Base class for top-level module screens.

Each module screen is kept in its own file for clean, scalable ownership.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.app import Binding
from textual.containers import Container, Vertical
from textual.screen import Screen
from textual.widgets import Static
from rich.panel import Panel
from rich.text import Text

from tui.widgets.global_chrome import StatusChrome, TopChrome
from tui.widgets.tab_shell import TabShell


class BaseModuleScreen(Screen[None]):
    """Reusable scaffold for module tabs.

    Screen behavior:
    - Every module screen renders the same top tab shell.
    - Body currently shows placeholder copy only.
    - API wiring will be layered in later without changing navigation architecture.
    """

    BINDINGS = [
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "base"
    TITLE = "Base"
    BODY_TEXT = ""
    STATUS_HINTS = "space:leader  ctrl+k:palette  tab:panel  j/k:move  ctrl+a:ai  q:quit"

    def on_mount(self) -> None:
        """Sync the chrome when this screen first appears."""

        self.sync_runtime_state()
        self.load_data()

    def on_screen_resume(self, event) -> None:
        """Sync the chrome again when Textual brings this screen back to front."""

        self.sync_runtime_state()

    def sync_runtime_state(self) -> None:
        """Push the current app state into the shared chrome widgets.

        This keeps mode labels, workspace names, and backend status current even
        after the app changes state or a screen is revisited from history.
        """

        from tui.widgets.global_chrome import StatusChrome, TopChrome

        top_chrome = self.query_one(TopChrome)
        top_chrome.mode = self.app.state.mode
        top_chrome.workspace = self.app.state.workspace_name
        top_chrome.backend_status = self.app.state.backend_status
        top_chrome.user_label = self.app.state.user_label
        top_chrome.screen_label = self.SCREEN_ID

        tab_shell = self.query_one(TabShell)
        tab_shell.active_tab = self.SCREEN_ID

        status_bar = self.query_one(StatusChrome)
        status_bar.hints = self.STATUS_HINTS

    def action_refresh_data(self) -> None:
        """Keyboard refresh hook (`r`) for all module screens."""

        self.load_data()

    def load_data(self) -> None:
        """Override in subclasses to trigger async API fetches."""

        return

    def set_body_text(self, text: str) -> None:
        """Update the main body panel text in place.

        This keeps screen updates compact and avoids remounting the full layout.
        """

        panel_widget = self.query("#screen-body").first()
        if panel_widget is None:
            return

        panel_widget.update(
            Panel(
                Text(text),
                title=f"{self.TITLE.upper()}",
                border_style="#38bdf8",
            )
        )

    def compose(self) -> ComposeResult:
        # Global chrome remains consistent across all screens to reduce cognitive load.
        yield TopChrome(
            mode=self.app.state.mode,
            screen_label=self.SCREEN_ID,
            workspace=self.app.state.workspace_name,
            backend_status=self.app.state.backend_status,
            user_label=self.app.state.user_label,
        )

        # Tab shell is a lightweight navigation affordance for leader shortcuts.
        yield TabShell(active_tab=self.SCREEN_ID)

        # The main content area is rendered as compact cards so the screen feels
        # denser and more intentional without needing vertical scrolling.
        yield Container(
            Vertical(
                Static(
                    Panel(
                        Text(self.BODY_TEXT or f"{self.TITLE} screen placeholder (no API integration yet)."),
                        title=f"{self.TITLE.upper()}",
                        border_style="#38bdf8",
                    ),
                    id="screen-body",
                ),
                Static(
                    Panel(
                        Text(self.STATUS_HINTS),
                        title="KEYS",
                        border_style="#a855f7",
                    )
                ),
                id="screen-card-stack",
            ),
            id="screen-shell",
        )

        # Contextual key hints appear on every screen and are easy to evolve.
        yield StatusChrome(self.STATUS_HINTS)

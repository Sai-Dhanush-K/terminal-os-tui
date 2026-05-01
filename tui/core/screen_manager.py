"""Screen manager for top-level tab navigation.

Why this exists:
- Keeps screen registration/switching logic out of `App`
- Provides one place to reason about top-level navigation policy
- Makes it easy to test/replace navigation behavior later
"""

from __future__ import annotations

from textual.app import App

from tui.screens.chat_screen import ChatScreen
from tui.screens.config_screen import ConfigScreen
from tui.screens.decisions_screen import DecisionsScreen
from tui.screens.docs_screen import DocsScreen
from tui.screens.focus_screen import FocusScreen
from tui.screens.people_screen import PeopleScreen
from tui.screens.situation_screen import SituationScreen
from tui.screens.tasks_screen import TasksScreen
from tui.screens.workspace_screen import WorkspaceScreen
from tui.state.app_state import TAB_ORDER


class ScreenManager:
    """Owns screen installation and tab-level screen switching.

    Textual screen stack behavior (important):
    - `install_screen(screen, name)` registers reusable screen instances by name.
    - `switch_screen(name)` swaps the currently visible installed screen.
    - `push_screen(modal)` adds an extra screen layer on top (used for overlays).
    """

    SCREEN_FACTORIES = {
        "situation": SituationScreen,
        "chat": ChatScreen,
        "tasks": TasksScreen,
        "decisions": DecisionsScreen,
        "focus": FocusScreen,
        "docs": DocsScreen,
        "config": ConfigScreen,
        "workspace": WorkspaceScreen,
        "people": PeopleScreen,
    }

    def __init__(self, app: App) -> None:
        self.app = app

    def install_default_screens(self) -> None:
        """Install all default tab screens into the app registry."""

        for tab_id in TAB_ORDER:
            screen_cls = self.SCREEN_FACTORIES[tab_id]
            self.app.install_screen(screen_cls(), tab_id)

    def switch_to(self, tab_id: str, push_history: bool = True) -> None:
        """Switch to a specific installed tab screen.

        `push_history=True` is used for intentional context switches so `Esc`
        can pop back to the previous screen, matching docs navigation rules.
        """

        if tab_id not in self.SCREEN_FACTORIES:
            self.app.notify(f"Unknown tab: {tab_id}")
            return

        previous = self.app.state.active_tab
        if push_history and previous != tab_id:
            self.app.state.push_history(previous)

        self.app.state.active_tab = tab_id
        self.app.switch_screen(tab_id)
        self.app.notify(f"Tab: {tab_id}")
        self.app.call_after_refresh(self.app.sync_active_screen_runtime_state)

    def next_tab(self) -> None:
        """Switch to next tab using state-driven order."""

        self.switch_to(self.app.state.next_tab(), push_history=False)

    def previous_tab(self) -> None:
        """Switch to previous tab using state-driven order."""

        self.switch_to(self.app.state.previous_tab(), push_history=False)

    def jump_home(self) -> None:
        """Jump straight to situation screen (`<leader>h`)."""

        self.switch_to("situation", push_history=True)

    def go_back(self) -> None:
        """Handle universal `Esc` back semantics for screens.

        Priority:
        1) Pop from history stack when available.
        2) If no history and not home, return home.
        3) If already home and no history, do nothing.
        """

        previous = self.app.state.pop_history()
        if previous:
            self.switch_to(previous, push_history=False)
            return

        if self.app.state.active_tab != "situation":
            self.switch_to("situation", push_history=False)

"""Centralized leader key command router.

Leader-key pattern:
- Press leader prefix (space in this app)
- Press command key (single-key command now, extensible later)
"""

from __future__ import annotations

from collections.abc import Callable
from inspect import isawaitable
from typing import Any

from textual.app import App


CommandHandler = Callable[[], Any]


class LeaderKeyRouter:
    """Maps single command keys to app actions."""

    def __init__(self, app: App) -> None:
        self.app = app
        self._commands: dict[str, CommandHandler] = {}

    def register_default_commands(self) -> None:
        """Register foundational leader-key commands.

        These are intentionally API-independent and frontend-only.
        """

        # Module jumps from navigation docs.
        self.register("h", lambda: self.app.screen_manager.jump_home())
        self.register("c", lambda: self.app.screen_manager.switch_to("chat"))
        self.register("t", lambda: self.app.screen_manager.switch_to("tasks"))
        self.register("d", lambda: self.app.screen_manager.switch_to("decisions"))
        self.register("f", lambda: self.app.screen_manager.switch_to("focus"))
        self.register("D", lambda: self.app.screen_manager.switch_to("docs"))
        self.register("g", lambda: self.app.screen_manager.switch_to("config"))
        self.register("w", lambda: self.app.screen_manager.switch_to("workspace"))
        self.register("p", lambda: self.app.screen_manager.switch_to("people"))

        # AI pane is an overlay, not a screen.
        self.register("a", lambda: self.app.overlay_manager.open("ai_pane"))

    def register(self, key: str, handler: CommandHandler) -> None:
        """Add or replace one leader command."""

        self._commands[key] = handler

    async def dispatch(self, key: str) -> bool:
        """Route a key to a registered command.

        Returns `True` when command exists (handled), else `False`.
        This allows the caller to decide whether to consume key events.
        """

        handler = self._commands.get(key)
        if handler is None:
            return False

        result = handler()
        if isawaitable(result):
            await result
        return True

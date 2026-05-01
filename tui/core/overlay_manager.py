"""Overlay manager for modal UI flows.

Overlays are transient screens displayed on top of the active tab screen.
In Textual this is modeled with `ModalScreen` + `push_screen`.
"""

from __future__ import annotations

from typing import Callable

from textual.app import App
from textual.screen import ModalScreen

from tui.overlays.ai_pane_overlay import AIPaneOverlay
from tui.overlays.command_palette_overlay import CommandPaletteOverlay
from tui.overlays.task_create_overlay import TaskCreateOverlay
from tui.overlays.task_detail_overlay import TaskDetailOverlay


OverlayFactory = Callable[[], ModalScreen]


class OverlayManager:
    """Central registry and launcher for overlays."""

    def __init__(self, app: App) -> None:
        self.app = app
        self._registry: dict[str, OverlayFactory] = {}

    def register_default_overlays(self) -> None:
        """Register built-in placeholder overlays."""

        self.register("command_palette", CommandPaletteOverlay)
        self.register("ai_pane", AIPaneOverlay)
        self.register("task_create", TaskCreateOverlay)
        self.register("task_detail", TaskDetailOverlay)

    def register(self, name: str, factory: OverlayFactory) -> None:
        """Register an overlay factory by key."""

        self._registry[name] = factory

    def open(self, name: str) -> None:
        """Push a modal overlay onto the screen stack.

        Screen stack behavior here:
        - Active tab screen stays mounted underneath.
        - Modal screen is pushed on top.
        - When the modal closes (dismiss/pop), user returns to prior tab screen.
        """

        factory = self._registry.get(name)
        if factory is None:
            self.app.notify(f"Unknown overlay: {name}")
            return

        self.app.push_screen(factory())

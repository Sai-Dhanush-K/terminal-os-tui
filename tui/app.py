"""Main Textual application for Terminal OS.

This module wires together:
1) Screen manager (tab-level navigation)
2) Overlay manager (modal stack operations)
3) Leader key router (centralized command dispatch)

No API calls are made here yet. This is a stable shell layer only.
"""

from __future__ import annotations

from textual.app import App, Binding
from textual.events import Key
from textual.screen import ModalScreen

from tui.api import BackendClient
from tui.core.leader_router import LeaderKeyRouter
from tui.core.overlay_manager import OverlayManager
from tui.core.screen_manager import ScreenManager
from tui.screens.login_screen import LoginScreen
from tui.state.app_state import AppState
from tui.screens.base_screen import BaseModuleScreen


class TerminalOSApp(App[None]):
    """Terminal OS root application.

    Textual's `App` owns the global screen stack.
    - Regular feature navigation uses installed screens and `switch_screen`.
    - Temporary overlays are pushed as modal screens on top of the stack.
    """

    TITLE = "Terminal OS"
    SUB_TITLE = "Terminal-native project operating system"
    CSS = """
    Screen {
        background: #0f172a;
    }

    TopChrome {
        height: 1;
        background: #111827;
        color: #e5e7eb;
        padding: 0 1;
    }

    StatusChrome {
        height: 1;
        background: #1e293b;
        color: #cbd5e1;
        padding: 0 1;
    }

    TabShell {
        height: 1;
        background: #0b1220;
        color: #a5b4fc;
        padding: 0 1;
    }

    Static {
        padding: 0 1;
    }

    #login-shell {
        width: 100%;
        height: 100%;
        align: center middle;
    }

    #login-card {
        width: 72;
        height: auto;
        border: round #38bdf8;
        background: #0b1220;
        padding: 1 2;
        color: #e2e8f0;
    }

    #login-card Input {
        background: #111827;
        border: round #334155;
        color: #f8fafc;
        margin: 0 0 1 0;
    }

    #login-card Button {
        margin: 0 1 0 0;
    }

    #login-card .login-fields {
        height: auto;
        margin: 1 0;
    }

    #login-card .login-actions {
        height: auto;
        margin: 0 0 1 0;
    }

    #login-status {
        color: #fbbf24;
    }

    #chat-shell {
        width: 100%;
        height: 1fr;
        padding: 0 1;
    }

    #chat-layout {
        width: 100%;
        height: 100%;
    }

    #chat-list-pane {
        width: 20%;
        min-width: 24;
        border: round #334155;
        background: #0b1220;
        padding: 1;
    }

    #chat-list-title {
        color: #fbbf24;
        text-style: bold;
        margin: 0 0 1 0;
    }

    #chat-list-body {
        color: #cbd5e1;
    }

    #chat-main-pane {
        width: 1fr;
        margin: 0 0 0 1;
        border: round #334155;
        background: #0b1220;
        padding: 1;
    }

    #chat-header {
        color: #67e8f9;
        text-style: bold;
        margin: 0 0 1 0;
    }

    #chat-message-body {
        height: 1fr;
        color: #e2e8f0;
        background: #111827;
        border: round #1f2937;
        padding: 1;
        margin: 0 0 1 0;
    }

    #chat-composer {
        background: #111827;
        border: round #38bdf8;
        color: #f8fafc;
    }

    #config-shell {
        width: 100%;
        height: 1fr;
        padding: 0 1;
    }

    #config-form {
        width: 100%;
        height: 100%;
        border: round #334155;
        background: #0b1220;
        padding: 1 2;
    }

    #config-title {
        color: #fbbf24;
        text-style: bold;
        margin: 0 0 1 0;
    }

    #config-form Input {
        margin: 0 0 1 0;
        background: #111827;
        border: round #334155;
        color: #f8fafc;
    }

    #config-help {
        color: #94a3b8;
        margin: 1 0 0 0;
    }
    """

    # Global keybindings available everywhere.
    # Leader mode is intentionally hidden from command palette labels (`show=False`)
    # because it behaves like a prefix key, not a direct command.
    BINDINGS = [
        Binding("tab", "next_tab", "Next Tab"),
        Binding("shift+tab", "previous_tab", "Previous Tab"),
        Binding("ctrl+k", "open_command_palette", "Command Palette"),
        Binding("ctrl+a", "toggle_ai_overlay", "AI Pane"),
        Binding("ctrl+l", "logout", "Logout"),
        Binding("space", "toggle_leader_mode", "Leader", show=False),
        Binding("escape", "escape", "Back"),
        Binding("ctrl+c", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.state = AppState()
        self.backend_client = BackendClient.from_environment()
        self.screen_manager = ScreenManager(self)
        self.overlay_manager = OverlayManager(self)
        self.leader_router = LeaderKeyRouter(self)

    def get_default_screen(self):
        """Provide Login as the first screen on the stack.

        Textual asks for the default screen during initial composition. Returning
        Login first gives the user an explicit entry point before the main shell.
        """

        return LoginScreen()

    def on_mount(self) -> None:
        """Initialize app architecture after Textual app startup.

        Order matters:
        1) Install all known screens
        2) Register overlay factories
        3) Register leader-key commands
        4) Seed the initial screen callback stack so later screen switches work
        """

        self.screen_manager.install_default_screens()
        self.overlay_manager.register_default_overlays()
        self.leader_router.register_default_commands()

        # Textual's `switch_screen` expects the current screen to have a result
        # callback on its internal stack. The first screen created via
        # `get_default_screen()` starts without one, so we seed the stack once.
        self.screen._push_result_callback(self, None)

        # Probe the local backend immediately so the chrome reflects whether the
        # Django server is reachable and whether auth/context data is available.
        self.run_worker(self._bootstrap_backend(), name="backend-bootstrap")

    def action_next_tab(self) -> None:
        """Move to the next top-level tab and refresh visible screen."""

        self.screen_manager.next_tab()

    def action_previous_tab(self) -> None:
        """Move to the previous top-level tab and refresh visible screen."""

        self.screen_manager.previous_tab()

    def action_toggle_leader_mode(self) -> None:
        """Enable leader mode so the next key is routed as a command.

        Leader mode pattern:
        - Press leader key (space here)
        - Press one command key
        - Router resolves command and exits leader mode
        """

        self.state.leader_mode = True
        self.state.mode = "LEADER"
        self.state.status_message = "Leader mode active: waiting for command key"
        self.notify(self.state.status_message)
        self.sync_active_screen_runtime_state()

    def action_cancel_leader(self) -> None:
        """Manually cancel leader mode without executing a command."""

        if self.state.leader_mode:
            self.state.leader_mode = False
            self.state.mode = "NORMAL"
            self.state.status_message = "Leader mode cancelled"
            self.notify(self.state.status_message)
            self.sync_active_screen_runtime_state()

    def action_open_command_palette(self) -> None:
        """Open command palette overlay from anywhere in the app."""

        self.overlay_manager.open("command_palette")

    def action_toggle_ai_overlay(self) -> None:
        """Open AI pane overlay from anywhere in the app.

        Future enhancement: this can become true toggle by tracking screen stack
        overlay identities. For shell phase, this opens a placeholder pane.
        """

        self.overlay_manager.open("ai_pane")

    def action_logout(self) -> None:
        """Explicit logout so session persists until user chooses to sign out."""

        self.run_worker(self._logout_and_return_to_login(), name="logout-flow")

    def action_escape(self) -> None:
        """Universal escape behavior, aligned with navigation docs.

        Esc priority:
        1) Exit leader mode if currently active
        2) Dismiss top modal overlay if one is open
        3) Go back one screen via screen history
        """

        if self.state.leader_mode:
            self.action_cancel_leader()
            return

        if isinstance(self.screen, ModalScreen):
            self.pop_screen()
            self.state.mode = "NORMAL"
            self.sync_active_screen_runtime_state()
            return

        self.screen_manager.go_back()
        self.sync_active_screen_runtime_state()

    async def on_key(self, event: Key) -> None:
        """Intercept keys while leader mode is active.

        This is the centralized key-routing hook. When leader mode is on,
        the router gets first chance to consume the next key. If it handles
        the key, we stop propagation so the active screen does not also process it.
        """

        if not self.state.leader_mode:
            return

        handled = await self.leader_router.dispatch(event.key)
        self.state.leader_mode = False
        self.state.mode = "NORMAL"

        if handled:
            event.stop()
        else:
            self.notify(f"No leader command mapped for key: {event.key}")

    async def _bootstrap_backend(self) -> None:
        """Load local backend state without blocking app startup."""

        snapshot = await self.backend_client.bootstrap()
        self.state.backend_online = snapshot.online
        self.state.backend_authenticated = snapshot.authenticated
        self.state.backend_status = snapshot.backend_status
        self.state.workspace_name = snapshot.workspace_name
        self.state.user_label = snapshot.user_label

        if snapshot.online:
            self.state.status_message = snapshot.backend_status

        self.call_after_refresh(self.sync_active_screen_runtime_state)

        if snapshot.authenticated:
            self.call_after_refresh(self._enter_main_shell)

    async def login_and_enter(self, email: str, password: str) -> None:
        """Log in against the local backend and move into the main shell."""

        snapshot = await self.backend_client.login(email, password)
        if not snapshot.online:
            self.state.backend_status = snapshot.backend_status
            self.call_after_refresh(self.sync_active_screen_runtime_state)
            return

        if not snapshot.authenticated or not snapshot.access_token:
            self.state.backend_status = snapshot.backend_status
            if snapshot.error:
                self.state.backend_status = f"{snapshot.backend_status} · {snapshot.error}"
            self.call_after_refresh(self.sync_active_screen_runtime_state)
            return

        self.backend_client.set_token(snapshot.access_token)
        await self._bootstrap_backend()

    def _enter_main_shell(self) -> None:
        """Switch from login into the main situation-first shell."""

        self.state.screen_history.clear()
        self.screen_manager.switch_to("situation", push_history=False)

    async def _logout_and_return_to_login(self) -> None:
        """Clear local/backend session and return to login screen."""

        snapshot = await self.backend_client.logout()
        self.state.backend_authenticated = False
        self.state.backend_status = snapshot.backend_status
        self.state.user_label = "guest"
        self.state.mode = "LOGIN"

        def _go_login() -> None:
            self.switch_screen(LoginScreen())

        self.call_after_refresh(_go_login)

    def sync_active_screen_runtime_state(self) -> None:
        """Push runtime state into the current screen chrome when possible."""

        current_screen = self.screen
        if isinstance(current_screen, BaseModuleScreen):
            current_screen.sync_runtime_state()
        elif isinstance(current_screen, LoginScreen):
            current_screen.sync_runtime_state()

"""Login screen for connecting Terminal OS to the local backend."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.app import Binding
from textual.screen import Screen
from textual.widgets import Button, Input, Static
from rich.text import Text

from tui.widgets.global_chrome import TopChrome


class LoginScreen(Screen[None]):
    """Compact login page that is keyboard friendly and fits the viewport."""

    BINDINGS = [
        Binding("tab", "next_field", "Next Field"),
        Binding("shift+tab", "previous_field", "Previous Field"),
        Binding("enter", "submit_login", "Submit"),
        Binding("escape", "quit_app", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield TopChrome(
            mode="LOGIN",
            screen_label="login",
            workspace="#engineering-ops",
            backend_status="API: connecting...",
            user_label="guest",
        )

        yield Container(
            Vertical(
                Static(Text.from_markup("[bold #38bdf8]Terminal OS[/]")),
                Static(
                    Text.from_markup(
                        "[bold white]Sign in to the local backend[/]\n"
                        "[dim]http://127.0.0.1:8000[/]"
                    )
                ),
                Vertical(
                    Static("Email"),
                    Input(placeholder="you@example.com", id="login-email"),
                    Static("Password"),
                    Input(placeholder="your password", password=True, id="login-password"),
                    classes="login-fields",
                ),
                Horizontal(
                    Button("Log in", id="login-submit", variant="primary"),
                    Button("Use env token", id="login-env", variant="default"),
                    classes="login-actions",
                ),
                Static("Ready to connect.", id="login-status"),
                Static("Tab/Shift+Tab move focus · Enter submits · Esc quits", expand=False),
                id="login-card",
            ),
            id="login-shell",
        )

    def on_mount(self) -> None:
        self.query_one("#login-email", Input).focus()
        self._sync_status()

    def on_screen_resume(self, event) -> None:
        self._sync_status()

    def action_next_field(self) -> None:
        self.focus_next()

    def action_previous_field(self) -> None:
        self.focus_previous()

    def action_submit_login(self) -> None:
        self._queue_login()

    def action_quit_app(self) -> None:
        self.app.exit()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "login-email":
            self.query_one("#login-password", Input).focus()
            return
        self._queue_login()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "login-submit":
            self._queue_login()
        elif event.button.id == "login-env":
            self._use_env_token()

    def _use_env_token(self) -> None:
        token = self.app.backend_client.token
        if not token:
            self._set_status("No token found in .env or TERMINAL_OS_ACCESS_TOKEN.")
            return

        self._set_status("Using token and refreshing backend state...")
        self.app.state.backend_status = "API: online · authenticated"
        self.app.state.backend_authenticated = True
        self.app.run_worker(self.app._bootstrap_backend(), name="backend-refresh")

    def _queue_login(self) -> None:
        email = self.query_one("#login-email", Input).value.strip()
        password = self.query_one("#login-password", Input).value

        if not email or not password:
            self._set_status("Enter both email and password.")
            return

        self._set_status("Signing in...")
        self.app.run_worker(self._do_login(email, password), name="login-submit")

    async def _do_login(self, email: str, password: str) -> None:
        snapshot = await self.app.backend_client.login(email, password)

        if not snapshot.online:
            self._set_status(snapshot.backend_status)
            return

        if not snapshot.authenticated or not snapshot.access_token:
            self._set_status(snapshot.error or snapshot.backend_status)
            return

        self.app.backend_client.set_token(snapshot.access_token)
        self.app.state.backend_status = snapshot.backend_status
        self.app.state.backend_authenticated = True
        self.app.state.mode = "NORMAL"
        self.app.state.user_label = snapshot.user_label
        self.app.state.status_message = "Login successful"
        await self.app._bootstrap_backend()

    def sync_runtime_state(self) -> None:
        """Update the visible status line from app state."""

        self._sync_status()

    def _set_status(self, message: str) -> None:
        self.query_one("#login-status", Static).update(message)

    def _sync_status(self) -> None:
        status_text = self.app.state.backend_status
        if self.app.state.backend_authenticated:
            status_text = f"{status_text} · logged in"
        self.query_one("#login-status", Static).update(status_text)

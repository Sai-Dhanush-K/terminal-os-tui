"""Configuration screen for workspace/team settings."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Container, Vertical
from textual.widgets import Button, Input, Static

from tui.screens.base_screen import BaseModuleScreen
from tui.widgets.global_chrome import StatusChrome, TopChrome
from tui.widgets.tab_shell import TabShell


class ConfigScreen(BaseModuleScreen):
    """Edit workspace configuration with keyboard-first controls."""

    BINDINGS = [
        Binding("ctrl+s", "save_config", "Save"),
        Binding("tab", "focus_next", "Next Field"),
        Binding("shift+tab", "focus_prev", "Prev Field"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "config"
    TITLE = "Config"
    BODY_TEXT = ""
    STATUS_HINTS = "tab/shift+tab:navigate fields  ctrl+s:save  r:reload"

    def compose(self) -> ComposeResult:
        yield TopChrome(
            mode=self.app.state.mode,
            screen_label=self.SCREEN_ID,
            workspace=self.app.state.workspace_name,
            backend_status=self.app.state.backend_status,
            user_label=self.app.state.user_label,
        )
        yield TabShell(active_tab=self.SCREEN_ID)

        yield Container(
            Vertical(
                Static("Team / Workspace Configuration", id="config-title"),
                Static("company_name"),
                Input(id="config-company-name", placeholder="Terminal OS"),
                Static("mission"),
                Input(id="config-mission", placeholder="Build terminal-first collaboration"),
                Static("stage"),
                Input(id="config-stage", placeholder="mvp"),
                Static("team_size"),
                Input(id="config-team-size", placeholder="6"),
                Static("stack"),
                Input(id="config-stack", placeholder="Django, DRF, Channels"),
                Static("sprint_goal"),
                Input(id="config-sprint-goal", placeholder="Ship realtime chat"),
                Static("blockers"),
                Input(id="config-blockers", placeholder="None"),
                Static("not_doing"),
                Input(id="config-not-doing", placeholder="Mobile app"),
                Button("Save Configuration", id="config-save", variant="primary"),
                Static("Ctrl+S to save; Tab/Shift+Tab to navigate", id="config-help"),
                id="config-form",
            ),
            id="config-shell",
        )

        yield StatusChrome(self.STATUS_HINTS)

    def on_mount(self) -> None:
        self.sync_runtime_state()
        self.load_data()
        self.query_one("#config-company-name", Input).focus()

    def action_focus_next(self) -> None:
        self.focus_next()

    def action_focus_prev(self) -> None:
        self.focus_previous()

    def action_save_config(self) -> None:
        self.app.run_worker(self._save_workspace_config(), name="save-workspace-config", group="screen-data", exclusive=True)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "config-save":
            self.action_save_config()

    def load_data(self) -> None:
        self.app.run_worker(self._load_workspace_config(), name="load-workspace-config", group="screen-data", exclusive=True)

    async def _load_workspace_config(self) -> None:
        result = await self.app.backend_client.get_workspace_context()
        if not result.get("ok"):
            self.app.notify(result.get("message", "Unable to load config"))
            return

        context = result.get("data", {}).get("context", {})
        if not isinstance(context, dict):
            context = {}

        def set_input(input_id: str, value: object) -> None:
            self.query_one(input_id, Input).value = "" if value is None else str(value)

        self.app.call_after_refresh(set_input, "#config-company-name", context.get("company_name", ""))
        self.app.call_after_refresh(set_input, "#config-mission", context.get("mission", ""))
        self.app.call_after_refresh(set_input, "#config-stage", context.get("stage", ""))
        self.app.call_after_refresh(set_input, "#config-team-size", context.get("team_size", ""))
        self.app.call_after_refresh(set_input, "#config-stack", context.get("stack", ""))
        self.app.call_after_refresh(set_input, "#config-sprint-goal", context.get("sprint_goal", ""))
        self.app.call_after_refresh(set_input, "#config-blockers", context.get("blockers", ""))
        self.app.call_after_refresh(set_input, "#config-not-doing", context.get("not_doing", ""))

    async def _save_workspace_config(self) -> None:
        team_size_raw = self.query_one("#config-team-size", Input).value.strip()
        team_size_value = int(team_size_raw) if team_size_raw.isdigit() else None

        payload = {
            "company_name": self.query_one("#config-company-name", Input).value.strip(),
            "mission": self.query_one("#config-mission", Input).value.strip(),
            "stage": self.query_one("#config-stage", Input).value.strip(),
            "team_size": team_size_value,
            "stack": self.query_one("#config-stack", Input).value.strip(),
            "sprint_goal": self.query_one("#config-sprint-goal", Input).value.strip(),
            "blockers": self.query_one("#config-blockers", Input).value.strip(),
            "not_doing": self.query_one("#config-not-doing", Input).value.strip(),
        }

        result = await self.app.backend_client.update_workspace_context(payload)
        if result.get("ok"):
            self.app.notify("Configuration saved")
            self.app.state.status_message = "Configuration updated"
        else:
            self.app.notify(result.get("message", "Failed to save configuration"))

        await self._load_workspace_config()

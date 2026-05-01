"""Focus screen placeholder."""

from datetime import date

from textual.app import Binding
from textual.events import Key

from tui.overlays.focus_edit_overlay import FocusEditOverlay
from tui.screens.base_screen import BaseModuleScreen


class FocusScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("i", "edit_focus", "Edit Focus"),
    ]

    SCREEN_ID = "focus"
    TITLE = "Focus"
    BODY_TEXT = (
        "YOUR FOCUS TODAY\n"
        "- build compact colorful shell\n"
        "- tighten login / keyboard flow\n"
        "\n"
        "TODAY'S TEAM\n"
        "- alice · TUI screens + backend login\n"
        "- bob · review and backend fixes\n"
        "- dave · docs + context updates"
    )
    STATUS_HINTS = "i:edit focus  j/k:scroll  h:history  r:refresh  ctrl+l:logout"
    _current_user_focus: str = ""

    def action_edit_focus(self) -> None:
        self.app.push_screen(FocusEditOverlay(initial_text=self._current_user_focus), self._on_focus_edit_closed)

    def _on_focus_edit_closed(self, content: str | None) -> None:
        if not content:
            return
        self.app.run_worker(self._submit_focus(content), name="submit-focus", group="screen-data", exclusive=True)

    async def _submit_focus(self, content: str) -> None:
        today = date.today().isoformat()
        result = await self.app.backend_client.set_user_focus(content=content, date_value=today)
        if result.get("ok"):
            self.app.state.status_message = "Focus updated"
            self.app.notify("Focus updated")
        else:
            self.app.notify(result.get("message", "Failed to update focus"))
        await self._load_focus_data()

    def load_data(self) -> None:
        self.app.run_worker(self._load_focus_data(), name="load-focus", group="screen-data", exclusive=True)

    async def _load_focus_data(self) -> None:
        today = date.today().isoformat()
        user_result = await self.app.backend_client.get_user_focus(today)
        team_result = await self.app.backend_client.get_team_focus(today)

        user_text = "not set"
        if user_result.get("ok"):
            focus = user_result.get("data", {}).get("focus", {})
            if isinstance(focus, dict):
                user_text = str(focus.get("content", "not set"))

        self._current_user_focus = "" if user_text == "not set" else user_text

        team_text = "not set"
        if team_result.get("ok"):
            focus = team_result.get("data", {}).get("focus", {})
            if isinstance(focus, dict):
                team_text = str(focus.get("content", "not set"))

        body = (
            "TODAY'S FOCUS\n"
            f"- mine: {user_text[:140]}\n"
            f"- team: {team_text[:140]}\n"
            "\n"
            f"Date: {today}"
        )
        self.app.call_after_refresh(self.set_body_text, body)

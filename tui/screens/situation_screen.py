"""Situation screen placeholder."""

from datetime import date

from tui.screens.base_screen import BaseModuleScreen


class SituationScreen(BaseModuleScreen):
    SCREEN_ID = "situation"
    TITLE = "Situation"
    BODY_TEXT = (
        "TEAM\n"
        "- alice online · focus: TUI screens\n"
        "- bob blocked · waiting on AWS creds\n"
        "- you not set yet · press f to submit focus\n"
        "\n"
        "NEEDS ATTENTION\n"
        "- 3 items total · one blocked task, one stale thread, one missing decision\n"
        "\n"
        "RECENT ACTIVITY\n"
        "- alice logged a decision this morning\n"
        "- bob shipped a backend fix last hour\n"
        "- 2 unread messages in #eng"
    )
    STATUS_HINTS = "j/k:move  enter:open  f:focus  ->:peek  r:refresh  ctrl+l:logout"

    def load_data(self) -> None:
        self.app.run_worker(self._load_situation_data(), name="load-situation", group="screen-data", exclusive=True)

    async def _load_situation_data(self) -> None:
        today = date.today().isoformat()
        tasks = await self.app.backend_client.list_tasks()
        decisions = await self.app.backend_client.list_decisions()
        team_focus = await self.app.backend_client.get_team_focus(today)
        notifications = await self.app.backend_client.list_notifications(unread_only=True)

        blocked_count = 0
        if tasks.get("ok") and isinstance(tasks.get("data"), dict):
            task_list = tasks["data"].get("tasks", [])
            if isinstance(task_list, list):
                blocked_count = len([task for task in task_list if isinstance(task, dict) and task.get("status") == "blocked"])

        decision_count = 0
        if decisions.get("ok") and isinstance(decisions.get("data"), dict):
            decision_list = decisions["data"].get("decisions", [])
            if isinstance(decision_list, list):
                decision_count = len(decision_list)

        team_focus_text = "not set"
        if team_focus.get("ok") and isinstance(team_focus.get("data"), dict):
            focus_obj = team_focus["data"].get("focus", {})
            if isinstance(focus_obj, dict):
                team_focus_text = str(focus_obj.get("content", "not set"))

        unread_notifications = 0
        if notifications.get("ok") and isinstance(notifications.get("data"), dict):
            notice_list = notifications["data"].get("notifications", [])
            if isinstance(notice_list, list):
                unread_notifications = len(notice_list)

        body = (
            "TEAM\n"
            f"- backend user: {self.app.state.user_label}\n"
            f"- workspace: {self.app.state.workspace_name}\n"
            "\n"
            "NEEDS ATTENTION\n"
            f"- blocked tasks: {blocked_count}\n"
            f"- decisions logged: {decision_count}\n"
            f"- unread notifications: {unread_notifications}\n"
            "\n"
            "TEAM FOCUS TODAY\n"
            f"- {team_focus_text[:120]}"
        )
        self.app.call_after_refresh(self.set_body_text, body)

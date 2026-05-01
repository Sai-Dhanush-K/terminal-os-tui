"""Workspace screen placeholder."""

from textual.app import Binding

from tui.screens.base_screen import BaseModuleScreen


class WorkspaceScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("m", "mark_notification_read", "Mark Notification Read"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "workspace"
    TITLE = "Workspace"
    BODY_TEXT = (
        "COMPANY\n"
        "- Terminal OS by Cirql Labs\n"
        "- terminal-native workspace + AI context engine\n"
        "\n"
        "TEAM\n"
        "- 4 people · Python/FastAPI · Go/Bubbletea · Redis · SQLite\n"
        "\n"
        "CURRENT FOCUS\n"
        "- ship functional TUI prototype by end of Feb"
    )
    STATUS_HINTS = "m:mark first notification read  r:refresh  ctrl+l:logout"
    _notification_cache: list[dict[str, object]]

    def on_mount(self) -> None:
        self._notification_cache = []
        super().on_mount()

    def action_mark_notification_read(self) -> None:
        self.app.run_worker(self._mark_notification_read(), name="mark-notification-read", group="screen-data", exclusive=True)

    async def _mark_notification_read(self) -> None:
        if not self._notification_cache:
            notifications_result = await self.app.backend_client.list_notifications(unread_only=True)
            notifications = notifications_result.get("data", {}).get("notifications", []) if notifications_result.get("ok") else []
            self._notification_cache = [item for item in notifications if isinstance(item, dict)] if isinstance(notifications, list) else []

        if not self._notification_cache:
            self.app.notify("No unread notifications available")
            return

        first_notification = self._notification_cache[0]
        notification_id = str(first_notification.get("id", ""))
        if not notification_id:
            self.app.notify("Selected notification has no id")
            return

        result = await self.app.backend_client.mark_notification_read(notification_id)
        if result.get("ok"):
            self.app.notify("Notification marked read")
            self.app.state.status_message = "Notification marked read"
        else:
            self.app.notify(result.get("message", "Failed to mark notification"))

        await self._load_workspace_data()

    def load_data(self) -> None:
        self.app.run_worker(self._load_workspace_data(), name="load-workspace", group="screen-data", exclusive=True)

    async def _load_workspace_data(self) -> None:
        context_result = await self.app.backend_client.get_workspace_context()
        sprints_result = await self.app.backend_client.list_sprints()
        docs_result = await self.app.backend_client.list_docs()
        people_result = await self.app.backend_client.list_people(active=True)
        presence_result = await self.app.backend_client.list_presence()
        notifications_result = await self.app.backend_client.list_notifications(unread_only=True)
        profile_result = await self.app.backend_client.get_profile()

        context = context_result.get("data", {}).get("context", {}) if context_result.get("ok") else {}
        if not isinstance(context, dict):
            context = {}

        sprints = sprints_result.get("data", {}).get("sprints", []) if sprints_result.get("ok") else []
        docs = docs_result.get("data", {}).get("docs", []) if docs_result.get("ok") else []
        people = people_result.get("data", {}).get("people", []) if people_result.get("ok") else []
        presence = presence_result.get("data", {}).get("presence", []) if presence_result.get("ok") else []
        notifications = notifications_result.get("data", {}).get("notifications", []) if notifications_result.get("ok") else []
        self._notification_cache = [item for item in notifications if isinstance(item, dict)] if isinstance(notifications, list) else []

        def status_label(result: dict[str, object]) -> str:
            if result.get("ok"):
                return "ok"
            status = result.get("status")
            return f"fail:{status if status is not None else 'net'}"

        body = (
            "WORKSPACE CONTEXT\n"
            f"- company: {context.get('company_name', 'n/a')}\n"
            f"- mission: {str(context.get('mission', 'n/a'))[:90]}\n"
            f"- stage: {context.get('stage', 'n/a')}\n"
            f"- sprint goal: {str(context.get('sprint_goal', 'n/a'))[:90]}\n\n"
            "LIVE API MODULE STATUS\n"
            f"- auth/profile: {status_label(profile_result)}\n"
            f"- workspace/context: {status_label(context_result)}\n"
            f"- sprints/list: {status_label(sprints_result)} ({len(sprints) if isinstance(sprints, list) else 0})\n"
            f"- docs/list: {status_label(docs_result)} ({len(docs) if isinstance(docs, list) else 0})\n"
            f"- people/list: {status_label(people_result)} ({len(people) if isinstance(people, list) else 0})\n"
            f"- people/presence: {status_label(presence_result)} ({len(presence) if isinstance(presence, list) else 0})\n"
            f"- notifications/list: {status_label(notifications_result)} ({len(notifications) if isinstance(notifications, list) else 0})\n\n"
            "NOTE\n"
            "- m marks first unread notification as read\n"
            "- detailed endpoint failures are tracked in NOTES.md"
        )
        self.app.call_after_refresh(self.set_body_text, body)

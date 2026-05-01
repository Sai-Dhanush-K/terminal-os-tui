"""People screen placeholder."""

from tui.screens.base_screen import BaseModuleScreen


class PeopleScreen(BaseModuleScreen):
    SCREEN_ID = "people"
    TITLE = "People"
    BODY_TEXT = (
        "alice · online · lead engineer\n"
        "- focus: TUI screens + backend login\n"
        "- skills: Go, Python, systems\n"
        "\n"
        "OWNED WORK\n"
        "- fix WebSocket Retry · overdue\n"
        "- write E2E tests\n"
        "\n"
        "NOTES\n"
        "- prefers async review over sync meetings"
    )
    STATUS_HINTS = "j/k:select  enter:open  i:edit notes  r:refresh  ctrl+l:logout"

    def load_data(self) -> None:
        self.app.run_worker(self._load_people_data(), name="load-people", group="screen-data", exclusive=True)

    async def _load_people_data(self) -> None:
        heartbeat_result = await self.app.backend_client.presence_heartbeat()
        people_result = await self.app.backend_client.list_people(active=True)
        presence_result = await self.app.backend_client.list_presence()

        if not people_result.get("ok"):
            status = people_result.get("status")
            if status in {404, 405}:
                text = "PEOPLE\n- people API not implemented yet in backend\n- planned endpoint: /api/people/"
            else:
                text = f"PEOPLE\n- {people_result.get('message', 'unable to load people')}"
            self.app.call_after_refresh(self.set_body_text, text)
            return

        people = people_result.get("data", {}).get("people", [])
        if not isinstance(people, list):
            people = []

        first_person = people[0] if people and isinstance(people[0], dict) else {}
        person_id = str(first_person.get("id", ""))
        person_result = await self.app.backend_client.get_person(person_id) if person_id else {"ok": False, "status": None}

        def status_label(result: dict[str, object]) -> str:
            if result.get("ok"):
                return "ok"
            status = result.get("status")
            return f"fail:{status if status is not None else 'net'}"

        presence_map: dict[str, dict[str, object]] = {}
        if presence_result.get("ok") and isinstance(presence_result.get("data"), dict):
            presence_rows = presence_result["data"].get("presence", [])
            if isinstance(presence_rows, list):
                for row in presence_rows:
                    if not isinstance(row, dict):
                        continue
                    user_id = str(row.get("user_id", ""))
                    if user_id:
                        presence_map[user_id] = row

        lines = []
        for person in people[:8]:
            if not isinstance(person, dict):
                continue
            person_id = str(person.get("id", ""))
            name = str(person.get("name", "unknown"))
            row = presence_map.get(person_id, {})
            is_online = bool(row.get("is_online"))
            status = str(row.get("status", person.get("status", "unknown")))
            last_seen = str(row.get("last_seen", ""))[:16]
            online_label = "online" if is_online else "offline"
            lines.append(f"- {name} · {online_label} · {status} · last_seen:{last_seen or 'n/a'}")

        presence = presence_result.get("data", {}).get("presence", []) if presence_result.get("ok") else []
        presence_count = len(presence) if isinstance(presence, list) else 0

        body = (
            "PEOPLE\n"
            + ("\n".join(lines) if lines else "- no people data")
            + "\n\n"
            + "API STATUS\n"
            + f"- presence heartbeat: {status_label(heartbeat_result)}\n"
            + f"- list people: {status_label(people_result)}\n"
            + f"- list presence: {status_label(presence_result)} ({presence_count})\n"
            + f"- get person: {status_label(person_result)}"
        )
        self.app.call_after_refresh(self.set_body_text, body)

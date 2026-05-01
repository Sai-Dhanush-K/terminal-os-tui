"""Local backend client for Terminal OS.

This connects the Textual shell to the local Django backend at
http://127.0.0.1:8000/ by default.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

import httpx


@dataclass
class BackendSnapshot:
    """Minimal connection snapshot for shell-level runtime state."""

    online: bool = False
    authenticated: bool = False
    status_code: int | None = None
    backend_status: str = "API: connecting..."
    workspace_name: str = "#engineering-ops"
    user_label: str = "guest"
    access_token: str | None = None
    refresh_token: str | None = None
    user_id: str | None = None
    error: str | None = None


class BackendClient:
    """Thin async client over the documented REST API."""

    SESSION_FILE = ".tui_session.json"

    def __init__(self, base_url: str, token: str | None = None, refresh_token: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.refresh_token = refresh_token

    def set_token(self, token: str | None, refresh_token: str | None = None) -> None:
        """Update auth tokens and persist local session state."""

        self.token = token
        if refresh_token is not None:
            self.refresh_token = refresh_token
        self._persist_session()

    @classmethod
    def from_environment(cls) -> "BackendClient":
        """Create a client from environment settings.

        The base URL defaults to the user's requested local backend.
        If a JWT access token is available, authenticated endpoints are queried.
        """

        cls._load_dotenv()

        base_url = os.environ.get("TERMINAL_OS_API_BASE_URL", "http://127.0.0.1:8000")
        token = os.environ.get("TERMINAL_OS_ACCESS_TOKEN")
        refresh_token = os.environ.get("TERMINAL_OS_REFRESH_TOKEN")

        session = cls._load_session_data()
        session_token = session.get("access_token") if isinstance(session.get("access_token"), str) else None
        session_refresh = session.get("refresh_token") if isinstance(session.get("refresh_token"), str) else None

        # Explicit env var wins; local session is fallback for "stay logged in" UX.
        return cls(
            base_url=base_url,
            token=token or session_token,
            refresh_token=refresh_token or session_refresh,
        )

    @staticmethod
    def _load_dotenv() -> None:
        """Load a local .env file into process environment if present.

        This keeps the frontend self-contained for local development without
        requiring the user to manually export variables in the shell.
        """

        env_path = Path.cwd() / ".env"
        if not env_path.exists():
            return

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

    @classmethod
    def _session_path(cls) -> Path:
        return Path.cwd() / cls.SESSION_FILE

    @classmethod
    def _load_session_data(cls) -> dict[str, object]:
        path = cls._session_path()
        if not path.exists():
            return {}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return payload if isinstance(payload, dict) else {}

    def _persist_session(self) -> None:
        path = self._session_path()
        if not self.token:
            if path.exists():
                try:
                    path.unlink()
                except OSError:
                    pass
            return

        payload = {
            "access_token": self.token,
            "refresh_token": self.refresh_token,
            "base_url": self.base_url,
        }
        try:
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except OSError:
            # Session persistence is best-effort and should not block app usage.
            pass

    async def login(self, email: str, password: str) -> BackendSnapshot:
        """Authenticate against `/api/auth/login/` and return token metadata."""

        timeout = httpx.Timeout(10.0)
        async with httpx.AsyncClient(base_url=self.base_url, timeout=timeout) as client:
            try:
                response = await client.post(
                    "/api/auth/login/",
                    json={"email": email, "password": password},
                )
            except httpx.HTTPError as error:
                return BackendSnapshot(
                    online=False,
                    authenticated=False,
                    backend_status=f"API: offline ({error.__class__.__name__})",
                    error=str(error),
                )

            snapshot = BackendSnapshot(online=True, status_code=response.status_code)

            if response.status_code not in {200, 201}:
                snapshot.backend_status = f"API: login failed ({response.status_code})"
                snapshot.error = self._safe_error_message(response)
                return snapshot

            payload = self._safe_json(response)
            token_data = self._extract_token_data(payload)
            snapshot.authenticated = True
            snapshot.access_token = token_data.get("access")
            snapshot.refresh_token = token_data.get("refresh")
            snapshot.user_id = token_data.get("user_id")
            snapshot.backend_status = "API: online · authenticated"
            self.set_token(snapshot.access_token, snapshot.refresh_token)
            return snapshot

    async def logout(self) -> BackendSnapshot:
        """Clear session locally and call logout endpoint when available."""

        if self.refresh_token:
            await self.request(
                "POST",
                "/api/auth/logout/",
                auth=False,
                json_body={"refresh": self.refresh_token},
            )

        self.token = None
        self.refresh_token = None
        self._persist_session()
        return BackendSnapshot(online=True, authenticated=False, backend_status="Logged out")

    async def bootstrap(self) -> BackendSnapshot:
        """Probe the backend and opportunistically load authenticated metadata."""

        headers: dict[str, str] = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        snapshot = BackendSnapshot()
        timeout = httpx.Timeout(5.0)

        async with httpx.AsyncClient(base_url=self.base_url, timeout=timeout, headers=headers) as client:
            try:
                response = await client.get("/api/auth/profile/")
            except httpx.HTTPError as error:
                snapshot.error = str(error)
                snapshot.backend_status = f"API: offline ({error.__class__.__name__})"
                return snapshot

            snapshot.online = True
            snapshot.status_code = response.status_code

            if response.status_code == 200:
                snapshot.authenticated = True
                profile = self._extract_user(response)
                snapshot.user_label = profile.get("name") or profile.get("email") or "authenticated"
                snapshot.user_id = profile.get("id") if isinstance(profile.get("id"), str) else None
                workspace_response = await self._safe_get(client, "/api/workspace/context/")
                if workspace_response is not None and workspace_response.status_code == 200:
                    workspace = self._extract_workspace(workspace_response)
                    snapshot.workspace_name = workspace.get("company_name") or snapshot.workspace_name
                snapshot.backend_status = "API: online · authenticated"
                return snapshot

            if response.status_code in {401, 403}:
                snapshot.backend_status = "API: online · auth required"
                return snapshot

            snapshot.backend_status = f"API: online · status {response.status_code}"
            return snapshot

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, object] | None = None,
        json_body: dict[str, object] | None = None,
        auth: bool = True,
    ) -> dict[str, object]:
        """Perform a single REST request and return a normalized result object."""

        headers: dict[str, str] = {}
        if auth and self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        timeout = httpx.Timeout(10.0)
        async with httpx.AsyncClient(base_url=self.base_url, timeout=timeout, headers=headers) as client:
            try:
                response = await client.request(method, path, params=params, json=json_body)
            except httpx.HTTPError as error:
                return {
                    "ok": False,
                    "status": None,
                    "message": f"Network error: {error.__class__.__name__}",
                    "data": {},
                    "errors": {"detail": str(error)},
                }

        payload = self._safe_json(response)
        message = payload.get("message") if isinstance(payload.get("message"), str) else ""
        data = payload.get("data") if isinstance(payload.get("data"), dict) else {}
        errors = payload.get("errors")
        ok = bool(payload.get("success")) if isinstance(payload, dict) else False

        if response.status_code >= 400 and not message:
            message = f"HTTP {response.status_code}"

        return {
            "ok": ok and response.status_code < 400,
            "status": response.status_code,
            "message": message,
            "data": data,
            "errors": errors,
        }

    async def get_workspace_context(self) -> dict[str, object]:
        return await self.request("GET", "/api/workspace/context/")

    async def create_workspace_context(self, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("POST", "/api/workspace/context/", json_body=payload)

    async def update_workspace_context(self, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", "/api/workspace/context/", json_body=payload)

    async def get_profile(self) -> dict[str, object]:
        return await self.request("GET", "/api/auth/profile/")

    async def refresh_access_token(self) -> dict[str, object]:
        if not self.refresh_token:
            return {
                "ok": False,
                "status": None,
                "message": "No refresh token available",
                "data": {},
                "errors": {"refresh": ["Missing refresh token"]},
            }

        result = await self.request(
            "POST",
            "/api/auth/refresh/",
            auth=False,
            json_body={"refresh": self.refresh_token},
        )
        if not result.get("ok"):
            return result

        token_data = self._extract_token_data({"data": result.get("data", {})})
        access = token_data.get("access")
        if isinstance(access, str) and access:
            self.set_token(access, self.refresh_token)
        return result

    async def get_user_focus(self, date_value: str) -> dict[str, object]:
        return await self.request("GET", "/api/focus/user/", params={"date": date_value})

    async def get_team_focus(self, date_value: str) -> dict[str, object]:
        return await self.request("GET", "/api/focus/team/", params={"date": date_value})

    async def set_user_focus(self, content: str, date_value: str) -> dict[str, object]:
        return await self.request(
            "POST",
            "/api/focus/user/",
            json_body={"content": content, "date": date_value},
        )

    async def set_team_focus(self, content: str, date_value: str) -> dict[str, object]:
        return await self.request(
            "POST",
            "/api/focus/team/",
            json_body={"content": content, "date": date_value},
        )

    async def list_sprints(self) -> dict[str, object]:
        return await self.request("GET", "/api/sprints/")

    async def create_sprint(self, name: str, start_date: str, end_date: str) -> dict[str, object]:
        return await self.request(
            "POST",
            "/api/sprints/",
            json_body={"name": name, "start_date": start_date, "end_date": end_date},
        )

    async def list_decisions(self) -> dict[str, object]:
        return await self.request("GET", "/api/decisions/")

    async def create_decision(self, title: str, content: str) -> dict[str, object]:
        return await self.request("POST", "/api/decisions/", json_body={"title": title, "content": content})

    async def get_decision(self, decision_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/decisions/{decision_id}/")

    async def update_decision(self, decision_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", f"/api/decisions/{decision_id}/", json_body=payload)

    async def delete_decision(self, decision_id: str) -> dict[str, object]:
        return await self.request("DELETE", f"/api/decisions/{decision_id}/")

    async def add_decision_mention(self, decision_id: str, user_id: str) -> dict[str, object]:
        return await self.request(
            "POST",
            f"/api/decisions/{decision_id}/mentions/",
            json_body={"user_id": user_id},
        )

    async def list_tasks(self, status: str | None = None) -> dict[str, object]:
        params = {"status": status} if status else None
        return await self.request("GET", "/api/tasks/", params=params)

    async def get_task(self, task_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/tasks/{task_id}/")

    async def create_task(
        self,
        title: str,
        description: str | None = None,
        priority: str | None = None,
        due_date: str | None = None,
    ) -> dict[str, object]:
        payload: dict[str, object] = {"title": title}
        if description:
            payload["description"] = description
        if priority:
            payload["priority"] = priority
        if due_date:
            payload["due_date"] = due_date
        return await self.request("POST", "/api/tasks/", json_body=payload)

    async def update_task(self, task_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", f"/api/tasks/{task_id}/", json_body=payload)

    async def delete_task(self, task_id: str) -> dict[str, object]:
        return await self.request("DELETE", f"/api/tasks/{task_id}/")

    async def list_subtasks(self, task_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/tasks/{task_id}/subtasks/")

    async def create_subtask(self, task_id: str, title: str) -> dict[str, object]:
        return await self.request("POST", f"/api/tasks/{task_id}/subtasks/", json_body={"title": title})

    async def update_subtask(self, subtask_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", f"/api/tasks/subtasks/{subtask_id}/", json_body=payload)

    async def delete_subtask(self, subtask_id: str) -> dict[str, object]:
        return await self.request("DELETE", f"/api/tasks/subtasks/{subtask_id}/")

    async def list_task_comments(self, task_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/tasks/{task_id}/comments/")

    async def add_task_comment(self, task_id: str, content: str) -> dict[str, object]:
        return await self.request("POST", f"/api/tasks/{task_id}/comments/", json_body={"content": content})

    async def list_task_blockers(self, task_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/tasks/{task_id}/blockers/")

    async def set_task_blocker(self, task_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("POST", f"/api/tasks/{task_id}/blockers/", json_body=payload)

    async def list_channels(self) -> dict[str, object]:
        return await self.request("GET", "/api/chat/channels/")

    async def create_channel(self, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("POST", "/api/chat/channels/", json_body=payload)

    async def list_messages(self, channel_id: str) -> dict[str, object]:
        return await self.request("GET", "/api/chat/messages/", params={"channel_id": channel_id})

    async def create_message(self, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("POST", "/api/chat/messages/", json_body=payload)

    async def update_message(self, message_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", f"/api/chat/messages/{message_id}/", json_body=payload)

    async def delete_message(self, message_id: str) -> dict[str, object]:
        return await self.request("DELETE", f"/api/chat/messages/{message_id}/")

    async def create_thread(self, parent_message_id: str) -> dict[str, object]:
        return await self.request("POST", "/api/chat/threads/", json_body={"parent_message_id": parent_message_id})

    async def get_thread(self, message_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/chat/threads/{message_id}/")

    # Planned/new APIs listed in docs (safe even when backend has not implemented yet).
    async def list_docs(self, folder: str | None = None, q: str | None = None) -> dict[str, object]:
        params: dict[str, object] = {}
        if folder:
            params["folder"] = folder
        if q:
            params["q"] = q
        return await self.request("GET", "/api/docs/", params=params or None)

    async def create_doc(self, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("POST", "/api/docs/", json_body=payload)

    async def get_doc(self, doc_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/docs/{doc_id}/")

    async def update_doc(self, doc_id: str, payload: dict[str, object]) -> dict[str, object]:
        return await self.request("PATCH", f"/api/docs/{doc_id}/", json_body=payload)

    async def delete_doc(self, doc_id: str) -> dict[str, object]:
        return await self.request("DELETE", f"/api/docs/{doc_id}/")

    async def search_docs(self, query: str) -> dict[str, object]:
        return await self.request("GET", "/api/docs/search/", params={"q": query})

    async def list_people(self, active: bool | None = None, q: str | None = None) -> dict[str, object]:
        params: dict[str, object] = {}
        if active is not None:
            params["active"] = active
        if q:
            params["q"] = q
        return await self.request("GET", "/api/people/", params=params or None)

    async def get_person(self, user_id: str) -> dict[str, object]:
        return await self.request("GET", f"/api/people/{user_id}/")

    async def update_person_notes(self, user_id: str, notes: str) -> dict[str, object]:
        return await self.request("PATCH", f"/api/people/{user_id}/notes/", json_body={"notes": notes})

    async def list_presence(self) -> dict[str, object]:
        return await self.request("GET", "/api/people/presence/")

    async def presence_heartbeat(self) -> dict[str, object]:
        return await self.request("POST", "/api/people/presence/heartbeat/", json_body={})

    async def list_notifications(self, unread_only: bool | None = None) -> dict[str, object]:
        params = {"unread_only": unread_only} if unread_only is not None else None
        return await self.request("GET", "/api/notifications/", params=params)

    async def mark_notification_read(self, notification_id: str) -> dict[str, object]:
        return await self.request("POST", f"/api/notifications/{notification_id}/read/", json_body={})

    async def _safe_get(self, client: httpx.AsyncClient, path: str) -> httpx.Response | None:
        try:
            return await client.get(path)
        except httpx.HTTPError:
            return None

    def _extract_user(self, response: httpx.Response) -> dict[str, object]:
        payload = self._safe_json(response)
        data = payload.get("data") if isinstance(payload, dict) else {}
        user = data.get("user") if isinstance(data, dict) else {}
        return user if isinstance(user, dict) else {}

    def _extract_workspace(self, response: httpx.Response) -> dict[str, object]:
        payload = self._safe_json(response)
        data = payload.get("data") if isinstance(payload, dict) else {}
        context = data.get("context") if isinstance(data, dict) else {}
        return context if isinstance(context, dict) else {}

    def _safe_json(self, response: httpx.Response) -> dict[str, object]:
        try:
            payload = response.json()
        except ValueError:
            return {}
        return payload if isinstance(payload, dict) else {}

    def _safe_error_message(self, response: httpx.Response) -> str:
        payload = self._safe_json(response)
        message = payload.get("message")
        if isinstance(message, str) and message:
            return message
        errors = payload.get("errors")
        if isinstance(errors, dict):
            return ", ".join(f"{key}: {value}" for key, value in errors.items())
        return f"HTTP {response.status_code}"

    def _extract_token_data(self, payload: dict[str, object]) -> dict[str, str | None]:
        data = payload.get("data") if isinstance(payload, dict) else {}
        if not isinstance(data, dict):
            return {}
        token = data.get("token")
        if isinstance(token, dict):
            return {
                "access": token.get("access") if isinstance(token.get("access"), str) else None,
                "refresh": token.get("refresh") if isinstance(token.get("refresh"), str) else None,
                "user_id": token.get("user_id") if isinstance(token.get("user_id"), str) else None,
            }
        access = data.get("access") if isinstance(data.get("access"), str) else None
        refresh = data.get("refresh") if isinstance(data.get("refresh"), str) else None
        user_id = data.get("user_id") if isinstance(data.get("user_id"), str) else None
        return {"access": access, "refresh": refresh, "user_id": user_id}

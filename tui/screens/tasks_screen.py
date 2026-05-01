"""Tasks screen with keyboard-first list interactions."""

from __future__ import annotations

from textual.app import Binding

from tui.overlays.task_create_overlay import TaskCreateOverlay
from tui.overlays.task_detail_overlay import TaskDetailOverlay
from tui.screens.base_screen import BaseModuleScreen


class TasksScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("j", "next_task", "Next Task"),
        Binding("k", "previous_task", "Previous Task"),
        Binding("down", "next_task", "Next Task"),
        Binding("up", "previous_task", "Previous Task"),
        Binding("n", "new_task", "New Task"),
        Binding("enter", "open_task_detail", "Task Detail"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "tasks"
    TITLE = "Tasks"
    BODY_TEXT = "Loading tasks..."
    STATUS_HINTS = "j/k or up/down:select  enter:detail  n:new task  r:refresh  ctrl+l:logout"

    _tasks: list[dict[str, object]]
    _cursor: int

    def on_mount(self) -> None:
        self._tasks = []
        self._cursor = 0
        super().on_mount()

    def action_next_task(self) -> None:
        if not self._tasks:
            return
        self._cursor = min(self._cursor + 1, len(self._tasks) - 1)
        self._render_tasks_body()

    def action_previous_task(self) -> None:
        if not self._tasks:
            return
        self._cursor = max(self._cursor - 1, 0)
        self._render_tasks_body()

    def action_new_task(self) -> None:
        self.app.push_screen(TaskCreateOverlay(), self._on_task_create_closed)

    def _on_task_create_closed(self, payload: dict[str, str] | None) -> None:
        if not payload:
            return
        self.app.run_worker(self._submit_new_task(payload), name="create-task", group="screen-data", exclusive=True)

    async def _submit_new_task(self, payload: dict[str, str]) -> None:
        result = await self.app.backend_client.create_task(
            title=payload.get("title", ""),
            description=payload.get("description") or None,
            priority=payload.get("priority") or None,
            due_date=payload.get("due_date") or None,
        )
        if result.get("ok"):
            self.app.notify("Task created")
            self.app.state.status_message = "Task created"
        else:
            self.app.notify(result.get("message", "Failed to create task"))
        await self._load_tasks_data()

    def action_open_task_detail(self) -> None:
        if not self._tasks:
            return
        self.app.run_worker(self._open_task_detail(), name="task-detail", group="screen-data", exclusive=True)

    async def _open_task_detail(self) -> None:
        selected = self._tasks[self._cursor]
        task_id = str(selected.get("id", ""))
        if not task_id:
            self.app.call_after_refresh(lambda: self.app.push_screen(TaskDetailOverlay(task=selected)))
            return

        detail_result = await self.app.backend_client.get_task(task_id)
        subtasks_result = await self.app.backend_client.list_subtasks(task_id)
        comments_result = await self.app.backend_client.list_task_comments(task_id)
        blockers_result = await self.app.backend_client.list_task_blockers(task_id)

        detail_task = detail_result.get("data", {}).get("task", {}) if detail_result.get("ok") else {}
        task = detail_task if isinstance(detail_task, dict) and detail_task else dict(selected)

        subtasks = subtasks_result.get("data", {}).get("subtasks", []) if subtasks_result.get("ok") else []
        comments = comments_result.get("data", {}).get("comments", []) if comments_result.get("ok") else []
        blockers = blockers_result.get("data", {}).get("blockers", []) if blockers_result.get("ok") else []

        task["subtask_count"] = len(subtasks) if isinstance(subtasks, list) else 0
        task["comment_count"] = len(comments) if isinstance(comments, list) else 0
        task["blocker_count"] = len(blockers) if isinstance(blockers, list) else 0
        task["subtasks_preview"] = [
            str(item.get("title", "subtask"))
            for item in subtasks[:4]
            if isinstance(item, dict)
        ] if isinstance(subtasks, list) else []
        task["comments_preview"] = [
            str(item.get("content", ""))[:80]
            for item in comments[:3]
            if isinstance(item, dict)
        ] if isinstance(comments, list) else []

        if not detail_result.get("ok"):
            task["description"] = (
                f"{task.get('description', 'No description')}\n\n"
                f"detail api status: {detail_result.get('status')}"
            )

        self.app.call_after_refresh(lambda: self.app.push_screen(TaskDetailOverlay(task=task)))

    def load_data(self) -> None:
        self.app.run_worker(self._load_tasks_data(), name="load-tasks", group="screen-data", exclusive=True)

    async def _load_tasks_data(self) -> None:
        result = await self.app.backend_client.list_tasks()
        if not result.get("ok"):
            self._tasks = []
            self._cursor = 0
            self.app.call_after_refresh(self.set_body_text, f"TASKS\n- {result.get('message', 'Unable to load tasks')}")
            return

        tasks = result.get("data", {}).get("tasks", [])
        if not isinstance(tasks, list):
            tasks = []

        self._tasks = [task for task in tasks if isinstance(task, dict)]
        if not self._tasks:
            self._cursor = 0
        elif self._cursor >= len(self._tasks):
            self._cursor = len(self._tasks) - 1

        self.app.call_after_refresh(self._render_tasks_body)

    def _render_tasks_body(self) -> None:
        if not self._tasks:
            self.set_body_text("TASKS\n- no tasks yet\n\nPress n to create your first task.")
            return

        counts = {"blocked": 0, "in_progress": 0, "todo": 0, "done": 0}
        for task in self._tasks:
            status = str(task.get("status", "todo"))
            if status in counts:
                counts[status] += 1

        start = max(0, self._cursor - 4)
        end = min(len(self._tasks), start + 9)

        lines: list[str] = []
        for index in range(start, end):
            task = self._tasks[index]
            marker = ">" if index == self._cursor else " "
            title = str(task.get("title", "untitled"))
            status = str(task.get("status", "todo"))
            priority = str(task.get("priority", "medium"))
            due = str(task.get("due_date", ""))[:10] or "no due"
            lines.append(f"{marker} {title[:50]} · {status} · {priority} · {due}")

        selected = self._tasks[self._cursor]
        selected_title = str(selected.get("title", "untitled"))
        selected_description = str(selected.get("description", "No description"))

        body = (
            "TASK COUNTS\n"
            f"- blocked: {counts['blocked']}\n"
            f"- in progress: {counts['in_progress']}\n"
            f"- todo: {counts['todo']}\n"
            f"- done: {counts['done']}\n"
            "\n"
            f"TASK LIST ({self._cursor + 1}/{len(self._tasks)})\n"
            + "\n".join(lines)
            + "\n\n"
            + "SELECTED\n"
            + f"- {selected_title}\n"
            + f"- {selected_description[:140]}"
        )
        self.set_body_text(body)

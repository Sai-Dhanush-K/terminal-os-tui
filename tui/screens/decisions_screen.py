"""Decisions screen with keyboard-first list interactions."""

from __future__ import annotations

from textual.app import Binding

from tui.overlays.decision_detail_overlay import DecisionDetailOverlay
from tui.overlays.decision_create_overlay import DecisionCreateOverlay
from tui.screens.base_screen import BaseModuleScreen


class DecisionsScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("j", "next_decision", "Next Decision"),
        Binding("k", "previous_decision", "Previous Decision"),
        Binding("down", "next_decision", "Next Decision"),
        Binding("up", "previous_decision", "Previous Decision"),
        Binding("enter", "open_decision_detail", "Decision Detail"),
        Binding("n", "new_decision", "New Decision"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "decisions"
    TITLE = "Decisions"
    BODY_TEXT = "Loading decisions..."
    STATUS_HINTS = "j/k or up/down:select  enter:detail  n:new  r:refresh  ctrl+l:logout"

    _decisions: list[dict[str, object]]
    _cursor: int

    def on_mount(self) -> None:
        self._decisions = []
        self._cursor = 0
        super().on_mount()

    def action_next_decision(self) -> None:
        if not self._decisions:
            return
        self._cursor = min(self._cursor + 1, len(self._decisions) - 1)
        self._render_decisions_body()

    def action_previous_decision(self) -> None:
        if not self._decisions:
            return
        self._cursor = max(self._cursor - 1, 0)
        self._render_decisions_body()

    def action_open_decision_detail(self) -> None:
        if not self._decisions:
            return
        self.app.run_worker(self._open_decision_detail(), name="decision-detail", group="screen-data", exclusive=True)

    async def _open_decision_detail(self) -> None:
        selected = self._decisions[self._cursor]
        decision_id = str(selected.get("id", ""))
        if not decision_id:
            self.app.call_after_refresh(lambda: self.app.push_screen(DecisionDetailOverlay(decision=selected)))
            return

        detail_result = await self.app.backend_client.get_decision(decision_id)
        detail_decision = detail_result.get("data", {}).get("decision", {}) if detail_result.get("ok") else {}
        decision = detail_decision if isinstance(detail_decision, dict) and detail_decision else dict(selected)

        self.app.call_after_refresh(lambda: self.app.push_screen(DecisionDetailOverlay(decision=decision)))

    def action_new_decision(self) -> None:
        self.app.push_screen(DecisionCreateOverlay(), self._on_decision_create_closed)

    def _on_decision_create_closed(self, payload: dict[str, str] | None) -> None:
        if not payload:
            return
        self.app.run_worker(self._submit_new_decision(payload), name="create-decision", group="screen-data", exclusive=True)

    async def _submit_new_decision(self, payload: dict[str, str]) -> None:
        result = await self.app.backend_client.create_decision(
            title=payload.get("title", ""),
            content=payload.get("content", ""),
        )
        if result.get("ok"):
            self.app.notify("Decision created")
            self.app.state.status_message = "Decision created"
        else:
            self.app.notify(result.get("message", "Failed to create decision"))
        await self._load_decisions_data()

    def load_data(self) -> None:
        self.app.run_worker(self._load_decisions_data(), name="load-decisions", group="screen-data", exclusive=True)

    async def _load_decisions_data(self) -> None:
        result = await self.app.backend_client.list_decisions()
        if not result.get("ok"):
            self._decisions = []
            self._cursor = 0
            self.app.call_after_refresh(self.set_body_text, f"DECISIONS\n- {result.get('message', 'Unable to load decisions')}")
            return

        decisions = result.get("data", {}).get("decisions", [])
        if not isinstance(decisions, list):
            decisions = []

        self._decisions = [decision for decision in decisions if isinstance(decision, dict)]
        if not self._decisions:
            self._cursor = 0
        elif self._cursor >= len(self._decisions):
            self._cursor = len(self._decisions) - 1

        self.app.call_after_refresh(self._render_decisions_body)

    def _render_decisions_body(self) -> None:
        if not self._decisions:
            self.set_body_text("DECISIONS\n- no decisions yet\n\nDecisions logged by your team will appear here.")
            return

        start = max(0, self._cursor - 4)
        end = min(len(self._decisions), start + 9)

        lines: list[str] = []
        for index in range(start, end):
            decision = self._decisions[index]
            marker = ">" if index == self._cursor else " "
            title = str(decision.get("title", "untitled"))
            created = str(decision.get("created_at", ""))[:10]
            status = str(decision.get("status", "open"))
            lines.append(f"{marker} {title[:50]} · {created} · {status}")

        selected = self._decisions[self._cursor]
        selected_title = str(selected.get("title", "untitled"))
        selected_content = str(selected.get("content", "No content"))

        body = (
            f"DECISION LIST ({self._cursor + 1}/{len(self._decisions)})\n"
            + "\n".join(lines)
            + "\n\n"
            + "SELECTED\n"
            + f"- {selected_title}\n"
            + f"- {selected_content[:140]}"
        )
        self.set_body_text(body)

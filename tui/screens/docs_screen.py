"""Docs screen with keyboard-first list interactions."""

from __future__ import annotations

from textual.app import Binding

from tui.overlays.doc_detail_overlay import DocDetailOverlay
from tui.overlays.doc_create_overlay import DocCreateOverlay
from tui.screens.base_screen import BaseModuleScreen


class DocsScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("j", "next_doc", "Next Doc"),
        Binding("k", "previous_doc", "Previous Doc"),
        Binding("down", "next_doc", "Next Doc"),
        Binding("up", "previous_doc", "Previous Doc"),
        Binding("enter", "open_doc_detail", "Doc Detail"),
        Binding("n", "new_doc", "New Doc"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "docs"
    TITLE = "Docs"
    BODY_TEXT = "Loading docs..."
    STATUS_HINTS = "j/k or up/down:select  enter:open  n:new  r:refresh  ctrl+l:logout"

    _docs: list[dict[str, object]]
    _cursor: int

    def on_mount(self) -> None:
        self._docs = []
        self._cursor = 0
        super().on_mount()

    def action_next_doc(self) -> None:
        if not self._docs:
            return
        self._cursor = min(self._cursor + 1, len(self._docs) - 1)
        self._render_docs_body()

    def action_previous_doc(self) -> None:
        if not self._docs:
            return
        self._cursor = max(self._cursor - 1, 0)
        self._render_docs_body()

    def action_open_doc_detail(self) -> None:
        if not self._docs:
            return
        self.app.run_worker(self._open_doc_detail(), name="doc-detail", group="screen-data", exclusive=True)

    async def _open_doc_detail(self) -> None:
        selected = self._docs[self._cursor]
        doc_id = str(selected.get("id", ""))
        if not doc_id:
            self.app.call_after_refresh(lambda: self.app.push_screen(DocDetailOverlay(doc=selected)))
            return

        detail_result = await self.app.backend_client.get_doc(doc_id)
        detail_doc = detail_result.get("data", {}).get("doc", {}) if detail_result.get("ok") else {}
        doc = detail_doc if isinstance(detail_doc, dict) and detail_doc else dict(selected)

        self.app.call_after_refresh(lambda: self.app.push_screen(DocDetailOverlay(doc=doc)))

    def action_new_doc(self) -> None:
        self.app.push_screen(DocCreateOverlay(), self._on_doc_create_closed)

    def _on_doc_create_closed(self, payload: dict[str, str] | None) -> None:
        if not payload:
            return
        self.app.run_worker(self._submit_new_doc(payload), name="create-doc", group="screen-data", exclusive=True)

    async def _submit_new_doc(self, payload: dict[str, str]) -> None:
        result = await self.app.backend_client.create_doc(payload)
        if result.get("ok"):
            self.app.notify("Doc created")
            self.app.state.status_message = "Doc created"
        else:
            self.app.notify(result.get("message", "Failed to create doc"))
        await self._load_docs_data()

    def load_data(self) -> None:
        self.app.run_worker(self._load_docs_data(), name="load-docs", group="screen-data", exclusive=True)

    async def _load_docs_data(self) -> None:
        result = await self.app.backend_client.list_docs()
        if not result.get("ok"):
            self._docs = []
            self._cursor = 0
            status = result.get("status")
            if status in {404, 405}:
                text = "DOCS\n- docs API not implemented yet in backend\n- planned endpoint: /api/docs/"
            else:
                text = f"DOCS\n- {result.get('message', 'unable to load docs')}"
            self.app.call_after_refresh(self.set_body_text, text)
            return

        docs = result.get("data", {}).get("docs", [])
        if not isinstance(docs, list):
            docs = []

        self._docs = [doc for doc in docs if isinstance(doc, dict)]
        if not self._docs:
            self._cursor = 0
        elif self._cursor >= len(self._docs):
            self._cursor = len(self._docs) - 1

        self.app.call_after_refresh(self._render_docs_body)

    def _render_docs_body(self) -> None:
        if not self._docs:
            self.set_body_text("DOCS\n- no docs yet\n\nTeam docs will appear here.")
            return

        start = max(0, self._cursor - 4)
        end = min(len(self._docs), start + 9)

        lines: list[str] = []
        for index in range(start, end):
            doc = self._docs[index]
            marker = ">" if index == self._cursor else " "
            title = str(doc.get("title", "untitled"))
            folder = str(doc.get("folder", ""))
            created = str(doc.get("created_at", ""))[:10]
            lines.append(f"{marker} {title[:50]} · {folder[:20]} · {created}")

        selected = self._docs[self._cursor]
        selected_title = str(selected.get("title", "untitled"))
        selected_content = str(selected.get("content", "No content"))

        body = (
            f"DOC LIST ({self._cursor + 1}/{len(self._docs)})\n"
            + "\n".join(lines)
            + "\n\n"
            + "SELECTED\n"
            + f"- {selected_title}\n"
            + f"- {selected_content[:140]}"
        )
        self.set_body_text(body)

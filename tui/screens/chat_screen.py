"""Split-pane chat screen with channels, users (DMs), and messages."""

from __future__ import annotations

from textual.app import Binding, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Input, Static

from tui.screens.base_screen import BaseModuleScreen
from tui.widgets.global_chrome import StatusChrome, TopChrome
from tui.widgets.tab_shell import TabShell


class ChatScreen(BaseModuleScreen):
    BINDINGS = [
        Binding("j", "next_chat", "Next Chat"),
        Binding("k", "previous_chat", "Prev Chat"),
        Binding("down", "next_chat", "Next Chat"),
        Binding("up", "previous_chat", "Prev Chat"),
        Binding("escape", "escape_chat", "Escape"),
        Binding("enter", "open_selected_chat", "Open Chat"),
        Binding("i", "focus_composer", "Compose"),
        Binding("ctrl+enter", "send_message", "Send"),
        Binding("r", "refresh_data", "Refresh"),
    ]

    SCREEN_ID = "chat"
    TITLE = "Chat"
    BODY_TEXT = ""
    STATUS_HINTS = "j/k or up/down:select  i:compose  ctrl+enter:send  esc:leave input, esc again:back"

    _channels: list[dict[str, object]]
    _users: list[dict[str, object]]
    _combined_list: list[tuple[str, dict[str, object]]]  # (type, object) where type is "channel" or "user"
    _messages: list[dict[str, object]]
    _selected_index: int
    _user_name_map: dict[str, str]  # user_id -> name mapping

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
            Horizontal(
                Vertical(
                    Static("Chats", id="chat-list-title"),
                    Static("Loading chats...", id="chat-list-body"),
                    id="chat-list-pane",
                ),
                Vertical(
                    Static("No chat selected", id="chat-header"),
                    Static("", id="chat-message-body"),
                    Input(placeholder="Type message and press Ctrl+Enter to send", id="chat-composer"),
                    id="chat-main-pane",
                ),
                id="chat-layout",
            ),
            id="chat-shell",
        )

        yield StatusChrome(self.STATUS_HINTS)

    def on_mount(self) -> None:
        self._channels = []
        self._users = []
        self._combined_list = []
        self._messages = []
        self._selected_index = 0
        self._user_name_map = {}
        super().on_mount()

    def action_focus_composer(self) -> None:
        self.query_one("#chat-composer", Input).focus()

    def action_next_chat(self) -> None:
        if not self._combined_list:
            return
        self._selected_index = min(self._selected_index + 1, len(self._combined_list) - 1)
        self._render_chat_list()

    def action_previous_chat(self) -> None:
        if not self._combined_list:
            return
        self._selected_index = max(self._selected_index - 1, 0)
        self._render_chat_list()

    def action_open_selected_chat(self) -> None:
        self.app.run_worker(self._load_selected_messages(), name="chat-load-messages", group="screen-data", exclusive=True)

    def action_send_message(self) -> None:
        self.app.run_worker(self._send_composer_message(), name="chat-send-message", group="screen-data", exclusive=True)

    def action_escape_chat(self) -> None:
        composer = self.query_one("#chat-composer", Input)
        if composer.has_focus:
            composer.blur()
            self.app.notify("Chat input exited. Press Esc again to go back.")
            return
        self.app.action_escape()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "chat-composer":
            self.action_send_message()

    def load_data(self) -> None:
        self.app.run_worker(self._load_chat_data(), name="load-chat", group="screen-data", exclusive=True)

    async def _load_chat_data(self) -> None:
        # Load channels
        channels_result = await self.app.backend_client.list_channels()
        channels = []
        if channels_result.get("ok"):
            channels = channels_result.get("data", {}).get("channels", [])
            if not isinstance(channels, list):
                channels = []
        self._channels = [ch for ch in channels if isinstance(ch, dict)]

        # Load users
        users_result = await self.app.backend_client.list_people(active=True)
        users = []
        if users_result.get("ok"):
            users = users_result.get("data", {}).get("people", [])
            if not isinstance(users, list):
                users = []
        self._users = [u for u in users if isinstance(u, dict)]

        # Build user name map for message display
        self._user_name_map.clear()
        for user in self._users:
            user_id = str(user.get("id", ""))
            user_name = str(user.get("name", "") or user.get("email", "") or f"User {user_id[:8]}")
            if user_id:
                self._user_name_map[user_id] = user_name

        # Build combined list: channels first, then users
        self._combined_list = []
        for channel in self._channels:
            self._combined_list.append(("channel", channel))
        for user in self._users:
            self._combined_list.append(("user", user))

        if not self._combined_list:
            self._selected_index = 0
            self._messages = []
            self.app.call_after_refresh(self._render_full_chat)
            return

        if self._selected_index >= len(self._combined_list):
            self._selected_index = len(self._combined_list) - 1

        await self._load_selected_messages()

    async def _load_selected_messages(self) -> None:
        selected_item = self._selected_chat()
        if selected_item is None:
            self._messages = []
            self.app.call_after_refresh(self._render_full_chat)
            return

        chat_type, chat_data = selected_item

        if chat_type == "channel":
            # Load messages for existing channel
            channel_id = str(chat_data.get("id", ""))
            if not channel_id:
                self._messages = []
                self.app.call_after_refresh(self._render_full_chat)
                return

            result = await self.app.backend_client.list_messages(channel_id)
            if result.get("ok"):
                messages = result.get("data", {}).get("messages", [])
                self._messages = [item for item in messages if isinstance(item, dict)] if isinstance(messages, list) else []
            else:
                self._messages = []
        else:
            # Load or create DM for selected user
            user_id = str(chat_data.get("id", ""))
            if not user_id:
                self._messages = []
                self.app.call_after_refresh(self._render_full_chat)
                return

            # Try to find or create DM channel with this user
            dm_channel = None
            for channel in self._channels:
                if str(channel.get("type", "")) == "dm":
                    member_ids = channel.get("member_ids", [])
                    if isinstance(member_ids, list) and user_id in [str(m) for m in member_ids]:
                        dm_channel = channel
                        break

            if not dm_channel:
                # Create new DM
                create_result = await self.app.backend_client.create_channel({"type": "dm", "member_ids": [user_id]})
                if create_result.get("ok"):
                    dm_data = create_result.get("data", {})
                    dm_channel_id = str(dm_data.get("id", ""))
                    if dm_channel_id:
                        dm_channel = dm_data
                else:
                    self._messages = []
                    self.app.call_after_refresh(self._render_full_chat)
                    return

            # Load messages for DM
            if dm_channel:
                channel_id = str(dm_channel.get("id", ""))
                if channel_id:
                    result = await self.app.backend_client.list_messages(channel_id)
                    if result.get("ok"):
                        messages = result.get("data", {}).get("messages", [])
                        self._messages = [item for item in messages if isinstance(item, dict)] if isinstance(messages, list) else []
                    else:
                        self._messages = []
                else:
                    self._messages = []
            else:
                self._messages = []

        self.app.call_after_refresh(self._render_full_chat)

    async def _send_composer_message(self) -> None:
        composer = self.query_one("#chat-composer", Input)
        raw_text = composer.value.strip()
        if not raw_text:
            return

        selected_item = self._selected_chat()
        if selected_item is None:
            self.app.notify("Select a chat first")
            return

        chat_type, chat_data = selected_item
        channel_id = str(chat_data.get("id", ""))

        if not channel_id:
            self.app.notify("Invalid selected chat")
            return

        result = await self.app.backend_client.create_message({"channel_id": channel_id, "content": raw_text})
        if result.get("ok"):
            composer.value = ""
            self.app.state.status_message = "Message sent"
            self.app.notify("Message sent")
            await self._load_selected_messages()
        else:
            self.app.notify(result.get("message", "Failed to send message"))

    def _selected_chat(self) -> tuple[str, dict[str, object]] | None:
        if not self._combined_list:
            return None
        if self._selected_index < 0 or self._selected_index >= len(self._combined_list):
            return None
        return self._combined_list[self._selected_index]

    def _render_full_chat(self) -> None:
        self._render_chat_list()
        self._render_chat_messages()

    def _render_chat_list(self) -> None:
        if not self._combined_list:
            self._set_chat_list_text("- no channels or users yet")
            return

        lines: list[str] = []
        for index, (chat_type, item) in enumerate(self._combined_list):
            marker = ">" if index == self._selected_index else " "

            if chat_type == "channel":
                name = str(item.get("name", "channel"))
                lines.append(f"{marker} [CH] {name[:26]}")
            else:
                # User item - show user name
                user_id = str(item.get("id", ""))
                user_name = self._user_name_map.get(user_id, str(item.get("name", "user")))
                lines.append(f"{marker} [DM] {user_name[:26]}")

        self._set_chat_list_text("\n".join(lines))

    def _render_chat_messages(self) -> None:
        selected_item = self._selected_chat()
        if selected_item is None:
            self.query_one("#chat-header", Static).update("No chat selected")
            self.query_one("#chat-message-body", Static).update("No messages")
            return

        chat_type, chat_data = selected_item

        if chat_type == "channel":
            name = str(chat_data.get("name", "channel"))
            prefix = "Channel"
        else:
            user_id = str(chat_data.get("id", ""))
            user_name = self._user_name_map.get(user_id, str(chat_data.get("name", "user")))
            name = user_name
            prefix = "DM with"

        self.query_one("#chat-header", Static).update(f"{prefix}: {name}")

        if not self._messages:
            self.query_one("#chat-message-body", Static).update("No messages yet. Type and press Ctrl+Enter to send.")
            return

        lines: list[str] = []
        for message in self._messages[-30:]:
            sender_id = message.get("sender") or message.get("created_by") or ""
            sender_name = self._user_name_map.get(str(sender_id), str(sender_id)) if sender_id else "unknown"
            content = str(message.get("content", ""))
            lines.append(f"{sender_name}: {content[:180]}")

        self.query_one("#chat-message-body", Static).update("\n".join(lines))

    def _set_chat_list_text(self, text: str) -> None:
        self.query_one("#chat-list-body", Static).update(text)


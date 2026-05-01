# API Integration Notes

Date: 2026-04-17

## Current Runtime Probe Result

The latest non-destructive probe from the TUI workspace was run after login and succeeded for almost all protected routes.

- Base URL used: http://127.0.0.1:8000
- Authenticated result: mostly HTTP 200 with one expected 404 data-state case

Successful probes (200):

- GET /api/auth/profile/
- GET /api/workspace/context/
- GET /api/focus/team/
- GET /api/decisions/
- GET /api/tasks/
- GET /api/chat/channels/
- GET /api/docs/
- GET /api/docs/search/
- GET /api/people/
- GET /api/people/presence/
- GET /api/notifications/
- GET /api/sprints/
- GET /api/decisions/{id}/
- GET /api/tasks/{id}/
- GET /api/tasks/{id}/subtasks/
- GET /api/tasks/{id}/comments/
- GET /api/tasks/{id}/blockers/
- GET /api/chat/messages/?channel_id=
- GET /api/people/{id}/
- GET /api/docs/{id}/

Non-200 probe result:

- GET /api/focus/user/ -> 404 (Focus not found for the given date)

Latest write-capable probe results:

- POST /api/chat/messages/ -> 201 (Message created successfully)
- GET /api/chat/threads/{message_id}/ -> 200 (verified after message create/list)
- POST /api/notifications/{id}/read/ -> skipped (no unread notification id available)

## UI Coverage Added In This Update

- Workspace screen now shows live API module status for auth/workspace/sprints/docs/people/presence/notifications.
- Situation screen now includes unread notifications count.
- Chat screen is now a split layout (left chat menu + right chat window + bottom composer input).
- Chat supports channels and DMs in one list (same backend table, different `type`).
- Chat composer supports sending message and setup commands:
	- `/channel <name>` create channel
	- `/dm <user_id>` create DM
- Decisions screen now probes decision detail endpoint from first decision when available.
- Docs screen now probes list/search/detail docs endpoints.
- People screen now probes list/presence/detail people endpoints and calls presence heartbeat.
- Tasks detail flow now calls get-task, subtasks, comments, blockers APIs before opening detail popup.
- Tasks now support both `j/k` and arrow keys for selection navigation.
- Task detail popup now includes subtask and comment previews.
- New Config tab added for editing team/workspace details with `Ctrl+S` save.

## Not Yet Fully Wired To UI Actions

These endpoints are available in client methods but do not yet have full keyboard action flows in screens:

- Workspace create/update
- Team focus set
- Sprint create
- Decision create/update/delete/mention actions
- Task update/delete and subtask/comment/blocker write actions
- Chat update/delete message actions
- Docs create/update/delete actions
- People update notes action

## Notes

- Some detail probes are intentionally skipped when list APIs return no IDs (for example, no tasks/channels/people).
- `/api/focus/user/` returning 404 is a valid application state when user focus is not set for the requested date.
- Chat screen navigation uses `j/k` or arrow keys; `Enter` opens selected chat; `i` focuses composer.
- Notification mark-read action is now available on Workspace screen using `m`.

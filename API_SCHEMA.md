# Terminal OS - API Schema (Source of Truth: Implemented Backend)

This document is generated from current Django URL routing, DRF views/serializers, and Channels websocket consumers/services.

Frontend connection target during local development:

- Base URL: `http://127.0.0.1:8000`
- Optional JWT env var used by the TUI shell: `TERMINAL_OS_ACCESS_TOKEN`

## 1. Auth

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Auth | Register User | /api/auth/register/ | POST | name, email, password, role?, domain?, type? | user_id | done | Public endpoint |
| Auth | Login | /api/auth/login/ | POST | email, password | token (JWT refresh/access) | done | Public endpoint |
| Auth | Get Profile | /api/auth/profile/ | GET | - | user object | done | JWT required |

## 2. Workspace Context

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Workspace | Create Context | /api/workspace/context/ | POST | company_name, mission?, stage?, team_size?, stack?, sprint_goal?, blockers?, not_doing? | context object | done | Singleton-style context |
| Workspace | Get Context | /api/workspace/context/ | GET | - | context object | done | 404 if not created |
| Workspace | Update Context | /api/workspace/context/ | PATCH | any editable context fields | updated context object | done | Partial update |

## 3. Focus

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Focus | Set User Focus | /api/focus/user/ | POST | content, date | focus object | done | JWT required |
| Focus | Get User Focus | /api/focus/user/ | GET | date (query param) | focus object | done | 404 when missing |
| Focus | Set Team Focus | /api/focus/team/ | POST | content, date | focus object | done | JWT required |
| Focus | Get Team Focus | /api/focus/team/ | GET | date (query param) | focus object | done | 404 when missing |

## 4. Sprint

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Sprint | Create Sprint | /api/sprints/ | POST | name, start_date, end_date | sprint object | done | end_date must be >= start_date |
| Sprint | List Sprints | /api/sprints/ | GET | - | sprints[] | done | Ordered by service default |

## 5. Decisions

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Decision | Create Decision | /api/decisions/ | POST | title, content | decision object | done | created_by is request user |
| Decision | List Decisions | /api/decisions/ | GET | - | decisions[] | done | Includes mentions |
| Decision | Get Decision | /api/decisions/{decision_id}/ | GET | - | decision object | done | 404 if not found |
| Decision | Update Decision | /api/decisions/{decision_id}/ | PATCH | title?, content? | updated decision object | done | Partial update |
| Decision | Delete Decision | /api/decisions/{decision_id}/ | DELETE | - | success | done | Hard delete |
| Decision | Add Mention | /api/decisions/{decision_id}/mentions/ | POST | user_id | mention object | done | Idempotent by service logic |

## 6. Tasks

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Task | Create Task | /api/tasks/ | POST | title, description?, status?, category?, priority?, assignee_id?, assignee_ids?, blocker_id?, blocker_note?, due_date? | task object | done | Broadcasts task_created |
| Task | List Tasks | /api/tasks/ | GET | status? (query param) | tasks[] | done | Optional status filter |
| Task | Get Task | /api/tasks/{task_id}/ | GET | - | task object | done | 404 if not found |
| Task | Update Task | /api/tasks/{task_id}/ | PATCH | any editable task fields | updated task object | done | Broadcasts task_updated |
| Task | Delete Task | /api/tasks/{task_id}/ | DELETE | - | success | done | Broadcasts task_deleted |

### 6.1 Subtasks

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| SubTask | List Subtasks | /api/tasks/{task_id}/subtasks/ | GET | - | subtasks[] | done | Parent task required |
| SubTask | Create Subtask | /api/tasks/{task_id}/subtasks/ | POST | title | subtask object | done | Broadcasts subtask_created |
| SubTask | Update Subtask | /api/tasks/subtasks/{subtask_id}/ | PATCH | title?, is_completed? | updated subtask object | done | Broadcasts subtask_updated |
| SubTask | Delete Subtask | /api/tasks/subtasks/{subtask_id}/ | DELETE | - | success | done | Broadcasts subtask_deleted |

### 6.2 Task Comments

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Task | List Comments | /api/tasks/{task_id}/comments/ | GET | - | comments[] | done | Parent task required |
| Task | Add Comment | /api/tasks/{task_id}/comments/ | POST | content | comment object | done | Broadcasts comment_added |

### 6.3 Task Blockers

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Task | List Blockers | /api/tasks/{task_id}/blockers/ | GET | - | blockers[] | done | Derived blocker payload |
| Task | Set Blocker | /api/tasks/{task_id}/blockers/ | POST | blocker_type (task|note), blocker_task_id?, blocker_note? | blockers[] | done | Broadcasts task_blocker_updated |

## 7. Chat (Channels, Messages, Threads)

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Chat | Create Channel | /api/chat/channels/ | POST | name?, type, member_ids? | channel object | done | JWT required |
| Chat | List Channels | /api/chat/channels/ | GET | - | channels[] | done | JWT required |
| Chat | Create Message | /api/chat/messages/ | POST | channel_id, content, thread_parent_id?, tag_user_ids? | message object | done | Broadcasts new_message |
| Chat | List Messages | /api/chat/messages/ | GET | channel_id (query param) | messages[] | done | 400 if channel_id missing |
| Chat | Update Message | /api/chat/messages/{message_id}/ | PATCH | content, tag_user_ids? | updated message object | done | Broadcasts message_updated |
| Chat | Delete Message | /api/chat/messages/{message_id}/ | DELETE | - | success | done | Broadcasts message_deleted |
| Chat | Create Thread View | /api/chat/threads/ | POST | parent_message_id | thread object | done | Returns parent + replies |
| Chat | Get Thread | /api/chat/threads/{message_id}/ | GET | - | thread object | done | Returns parent + replies |

## 8. WebSocket Routes and Events

### 8.1 Task Stream

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Task | Connect Task Stream | /ws/tasks/ | WS | - | connection_established | done | Group: tasks |

Accepted client events:
- ping -> pong

Server event types sent on this socket:
- task_created
- task_updated
- task_deleted
- subtask_created
- subtask_updated
- subtask_deleted
- comment_added
- task_blocker_updated

### 8.2 Chat Room Stream

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Chat | Connect Chat Room Stream | /ws/chat/{room_id}/ | WS | - | connection_established | done | Group: chat_{room_id}; closes with 4404 if room missing |

Accepted client events:
- ping -> pong
- send_message with data.content, data.thread_parent_id?, data.tags? -> send_ack (and broadcast new_message)

Server event types sent on this socket:
- new_message
- message_updated
- message_deleted

## Response Envelope

All REST endpoints use the same response shape:

```json
{
  "success": true,
  "message": "...",
  "data": {},
  "errors": null
}
```

## Documentation Sync Summary

- total endpoints found: 56 (54 REST method-path entries + 2 websocket routes)
- missing endpoint entries restored: 0
- outdated endpoints removed: 1

## 9. Additional Implemented APIs

These endpoints are now available in backend docs and represented in the frontend client/UI status views.

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| Auth | Refresh Token | /api/auth/refresh/ | POST | refresh | new access token | done | Enables long-lived sessions |
| Auth | Logout | /api/auth/logout/ | POST | refresh? | success | done | Frontend logout flow calls this when possible |
| Docs | List Docs | /api/docs/ | GET | folder?, q? | docs[] | done | Used by Docs screen |
| Docs | Create Doc | /api/docs/ | POST | title, content, folder?, tags? | doc object | done | Client method added |
| Docs | Get Doc | /api/docs/{doc_id}/ | GET | - | doc object | done | Docs screen probes detail endpoint |
| Docs | Update Doc | /api/docs/{doc_id}/ | PATCH | title?, content?, folder?, tags? | updated doc object | done | Client method added |
| Docs | Delete Doc | /api/docs/{doc_id}/ | DELETE | - | success | done | Client method added |
| Docs | Search Docs | /api/docs/search/ | GET | q | docs[] | done | Docs screen probes search endpoint |
| People | List People | /api/people/ | GET | active?, q? | people[] | done | People screen uses active filter |
| People | Get Person | /api/people/{user_id}/ | GET | - | person object | done | People screen probes detail endpoint |
| People | Update Person Notes | /api/people/{user_id}/notes/ | PATCH | notes | person object | done | Client method added |
| People | List Presence | /api/people/presence/ | GET | - | presence[] | done | Situation/People coverage |
| People | Presence Heartbeat | /api/people/presence/heartbeat/ | POST | - | presence object | done | People screen pings activity |
| Notifications | List Notifications | /api/notifications/ | GET | unread_only? | notifications[] | done | Workspace/Situation coverage |
| Notifications | Mark Read | /api/notifications/{notification_id}/read/ | POST | - | success | done | Client method added |

## 10. Missing / Planned APIs

These endpoints are inferred from the frontend screens and navigation design, but they are not present in the current backend schema above. Use this list as a build backlog.

| Module | Name | Endpoint | Method | Input | Output | Status | Remarks |
| ------ | ---- | -------- | ------ | ----- | ------ | ------ | ------- |
| AI | Suggest Context | /api/ai/suggestions/ | POST | screen, selection, context | suggestions[] | planned | For AI pane overlay |
| AI | Confirm Action | /api/ai/actions/ | POST | action_id, confirm | result | planned | Prevent silent writes |
| WebSocket | Notifications Stream | /ws/notifications/ | WS | - | notification events | planned | Live alerts stream |

## 11. Runtime Verification Snapshot (TUI Session)

Latest authenticated runtime probe against `http://127.0.0.1:8000`:

- `/api/auth/profile/` GET -> 200
- `/api/workspace/context/` GET -> 200
- `/api/focus/user/` GET -> 404 (valid when no focus exists for date)
- `/api/focus/team/` GET -> 200
- `/api/sprints/` GET -> 200
- `/api/decisions/` GET -> 200
- `/api/decisions/{id}/` GET -> 200
- `/api/tasks/` GET -> 200
- `/api/tasks/{id}/` GET -> 200
- `/api/tasks/{id}/subtasks/` GET -> 200
- `/api/tasks/{id}/comments/` GET -> 200
- `/api/tasks/{id}/blockers/` GET -> 200
- `/api/chat/channels/` GET -> 200
- `/api/chat/messages/` POST -> 201
- `/api/chat/messages/?channel_id=` GET -> 200
- `/api/chat/threads/{message_id}/` GET -> 200
- `/api/docs/` GET -> 200
- `/api/docs/search/` GET -> 200
- `/api/docs/{id}/` GET -> 200
- `/api/people/` GET -> 200
- `/api/people/presence/` GET -> 200
- `/api/people/presence/heartbeat/` POST -> 200 (when session token is valid)
- `/api/people/{id}/` GET -> 200
- `/api/notifications/` GET -> 200

Not yet verified in this session due to missing runtime entity id:

- `/api/notifications/{notification_id}/read/` POST

# Terminal OS — API Schema (WebSocket + REST MVP)

# Terminal OS — API Schema (WebSocket + REST MVP)

---

## 1\. Auth Module

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Auth | Register User | /auth/register | POST | name, email, password, role, domain | user_id | admin creates users |
| Auth | Login | /auth/login | POST | email, password | token | JWT |
| Auth | Get Profile | /auth/profile | GET | \-  | user object |     |

---

## 2\. Workspace Context

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Workspace | Get Context | /workspace/context | GET | \-  | context object |     |
| Workspace | Update Context | /workspace/context | PATCH | fields | updated object |     |

---

## 3\. Tasks (REST + Real-time via WS)

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Task | Create Task | /tasks | POST | title, description, assignee_id, category, due_date | task object | triggers WS event |
| Task | List Tasks | /tasks | GET | status (optional) | list of tasks |     |
| Task | Get Task | /tasks/{id} | GET | \-  | task object |     |
| Task | Update Task | /tasks/{id} | PATCH | fields | updated task | triggers WS event |
| Task | Delete Task | /tasks/{id} | DELETE | \-  | success | soft delete + WS |

---

## 4\. Subtasks

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| SubTask | Create | /tasks/{id}/subtasks | POST | title | subtask |     |
| SubTask | Update | /subtasks/{id} | PATCH | fields | updated |     |
| SubTask | Delete | /subtasks/{id} | DELETE | \-  | success |     |

---

## 5\. Task Comments

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Task | Add Comment | /tasks/{id}/comments | POST | content | comment | triggers WS |
| Task | List Comments | /tasks/{id}/comments | GET | \-  | comments |     |

---

## 6\. Task Blockers

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Task | Add Blocker | /tasks/{id}/blockers | POST | blocker_type, blocker_task_id/note | blocker |     |
| Task | List Blockers | /tasks/{id}/blockers | GET | \-  | blockers |     |

---

## 7\. Channels (Chat)

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Chat | Create Channel | /channels | POST | name, type | channel |     |
| Chat | List Channels | /channels | GET | \-  | channels |     |

---

## 8\. Messages (REST fallback)

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Chat | Get Messages | /messages | GET | channel_id | messages | initial load |
| Chat | Update Message | /messages/{id} | PATCH | content | updated |     |
| Chat | Delete Message | /messages/{id} | DELETE | \-  | success |     |

---

## 9\. Threads

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Chat | Get Thread | /threads/{id} | GET | \-  | messages |     |
| Chat | Create Thread | /threads | POST | parent_message_id | thread |     |

---

## 10\. Decisions

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Decision | Create | /decisions | POST | title, content | decision | markdown |
| Decision | List | /decisions | GET | \-  | decisions |     |
| Decision | Detail | /decisions/{id} | GET | \-  | decision |     |
| Decision | Update | /decisions/{id} | PATCH | content | updated |     |
| Decision | Delete | /decisions/{id} | DELETE | \-  | success |     |

---

## 11\. Decision Mentions

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Decision | Add Mention | /decisions/{id}/mentions | POST | user_id | success |     |

---

## 12\. Focus

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Focus | Set User Focus | /focus/user | POST | content, date | focus |     |
| Focus | Get User Focus | /focus/user | GET | date | focus |     |
| Focus | Set Team Focus | /focus/team | POST | content, date | focus |     |
| Focus | Get Team Focus | /focus/team | GET | date | focus |     |

---

## 13\. Sprint

| Module | Name | Endpoint | Method | Input | Output | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| Sprint | Create | /sprints | POST | name, start_date, end_date | sprint |     |
| Sprint | List | /sprints | GET | \-  | sprints |     |

---

# 14\. WebSocket Design (Core)

## Connection

```id="3bjq4g"
ws://server/ws
```

---

## Events Structure

```json
{
  "type": "event_type",
  "data": {}
}
```

---

## Chat Events

### Send Message

```json
{
  "type": "send_message",
  "data": {
    "channel_id": "uuid",
    "content": "text",
    "tags": []
  }
}
```

---

### Receive Message

```json
{
  "type": "new_message",
  "data": {
    "message": {}
  }
}
```

---

## Task Events

### Task Created

```json
{
  "type": "task_created",
  "data": { "task": {} }
}
```

### Task Updated

```json
{
  "type": "task_updated",
  "data": { "task": {} }
}
```

### Task Deleted

```json
{
  "type": "task_deleted",
  "data": { "task_id": "uuid" }
}
```

---

## Comment Events

```json
{
  "type": "comment_added",
  "data": { "comment": {} }
}
```

---

# Notes

- REST = initial data + fallback
- WebSocket = real-time updates
- No sync logic needed
- No local cache complexity

---

End of API Schema
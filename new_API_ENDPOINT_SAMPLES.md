# Terminal OS - API Endpoint Samples

This file contains request and response examples for all implemented APIs.
Source of truth: Django URLs, DRF views/serializers, and Channels consumers/services.

## Common Response Envelope

```json
{
  "success": true,
  "message": "...",
  "data": {},
  "errors": null
}
```

## Auth APIs

### 1. Register User

- Endpoint: /api/auth/register/
- Method: POST
- Auth: No

Headers:

```http
Content-Type: application/json
```

Request Body:

```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "password": "StrongPass123",
  "role": "dev",
  "domain": "engineering",
  "type": "member"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user_id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Validation failed",
  "data": {},
  "errors": {
    "email": [
      "This field is required."
    ]
  }
}
```

### 2. Login

- Endpoint: /api/auth/login/
- Method: POST
- Auth: No

Headers:

```http
Content-Type: application/json
```

Request Body:

```json
{
  "email": "alice@example.com",
  "password": "StrongPass123"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "token": {
      "access": "jwt_access_token",
      "refresh": "jwt_refresh_token",
      "user_id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
    }
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Invalid email or password",
  "data": {},
  "errors": {
    "code": "ERR_INVALID_CREDENTIALS"
  }
}
```

### 3. Get Profile

- Endpoint: /api/auth/profile/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Profile fetched successfully",
  "data": {
    "user": {
      "id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
      "email": "alice@example.com",
      "name": "Alice",
      "type": "member",
      "role": "dev",
      "timezone": null,
      "status": "active",
      "last_seen": null,
      "created_at": "2026-04-13T00:00:00Z",
      "updated_at": "2026-04-13T00:00:00Z"
    }
  },
  "errors": null
}
```

## Workspace APIs

### 4. Create Workspace Context

- Endpoint: /api/workspace/context/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "company_name": "Terminal OS",
  "mission": "Build terminal-first collaboration",
  "stage": "mvp",
  "team_size": 6,
  "stack": "Django, DRF, Channels",
  "sprint_goal": "Ship realtime chat",
  "blockers": "None",
  "not_doing": "Mobile app"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Workspace context created successfully",
  "data": {
    "context": {
      "id": "2be204f8-0498-4fd8-96f0-745fd9df8fcd",
      "company_name": "Terminal OS"
    }
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Workspace context already exists",
  "data": {},
  "errors": {
    "code": "ERR_WORKSPACE_CONTEXT_ALREADY_EXISTS"
  }
}
```

### 5. Get Workspace Context

- Endpoint: /api/workspace/context/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Workspace context fetched successfully",
  "data": {
    "context": {
      "id": "2be204f8-0498-4fd8-96f0-745fd9df8fcd",
      "company_name": "Terminal OS"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Workspace context not found",
  "data": {},
  "errors": {
    "code": "ERR_WORKSPACE_CONTEXT_NOT_FOUND"
  }
}
```

### 6. Update Workspace Context

- Endpoint: /api/workspace/context/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "sprint_goal": "Release tasks + chat APIs"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Workspace context updated successfully",
  "data": {
    "context": {
      "id": "2be204f8-0498-4fd8-96f0-745fd9df8fcd",
      "sprint_goal": "Release tasks + chat APIs"
    }
  },
  "errors": null
}
```

## Focus APIs

### 7. Set User Focus

- Endpoint: /api/focus/user/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "content": "Finish API tests",
  "date": "2026-04-13"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "User focus set successfully",
  "data": {
    "focus": {
      "id": "865e6ca0-6dd3-4943-8518-ce66771077f9",
      "content": "Finish API tests",
      "date": "2026-04-13"
    }
  },
  "errors": null
}
```

### 8. Get User Focus

- Endpoint: /api/focus/user/?date=2026-04-13
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "User focus fetched successfully",
  "data": {
    "focus": {
      "id": "865e6ca0-6dd3-4943-8518-ce66771077f9",
      "content": "Finish API tests",
      "date": "2026-04-13"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Focus not found for the given date",
  "data": {},
  "errors": {
    "code": "ERR_FOCUS_NOT_FOUND"
  }
}
```

### 9. Set Team Focus

- Endpoint: /api/focus/team/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "content": "Ship chat websocket",
  "date": "2026-04-13"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Team focus set successfully",
  "data": {
    "focus": {
      "id": "2b5fd533-93d3-4f6b-b7f1-d8368832f2e0",
      "content": "Ship chat websocket",
      "date": "2026-04-13"
    }
  },
  "errors": null
}
```

### 10. Get Team Focus

- Endpoint: /api/focus/team/?date=2026-04-13
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Team focus fetched successfully",
  "data": {
    "focus": {
      "id": "2b5fd533-93d3-4f6b-b7f1-d8368832f2e0",
      "content": "Ship chat websocket",
      "date": "2026-04-13"
    }
  },
  "errors": null
}
```

## Sprint APIs

### 11. Create Sprint

- Endpoint: /api/sprints/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "name": "Sprint 1",
  "start_date": "2026-04-13",
  "end_date": "2026-04-20"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Sprint created successfully",
  "data": {
    "sprint": {
      "id": "6e5f5bcf-b87b-44f3-8bd6-2f85c5ca5367",
      "name": "Sprint 1"
    }
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Validation failed",
  "data": {},
  "errors": {
    "end_date": [
      "end_date must be on or after start_date"
    ]
  }
}
```

### 12. List Sprints

- Endpoint: /api/sprints/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Sprint list fetched successfully",
  "data": {
    "sprints": []
  },
  "errors": null
}
```

## Decision APIs

### 13. Create Decision

- Endpoint: /api/decisions/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "title": "Adopt DRF",
  "content": "Decision content in markdown"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Decision created successfully",
  "data": {
    "decision": {
      "id": "523f9561-355f-48bc-9058-e0d5ecf7ec16",
      "title": "Adopt DRF"
    }
  },
  "errors": null
}
```

### 14. List Decisions

- Endpoint: /api/decisions/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Decision list fetched successfully",
  "data": {
    "decisions": []
  },
  "errors": null
}
```

### 15. Get Decision

- Endpoint: /api/decisions/{decision_id}/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Decision detail fetched successfully",
  "data": {
    "decision": {
      "id": "523f9561-355f-48bc-9058-e0d5ecf7ec16",
      "title": "Adopt DRF",
      "content": "Decision content in markdown"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Decision not found",
  "data": {},
  "errors": {
    "code": "ERR_DECISION_NOT_FOUND"
  }
}
```

### 16. Update Decision

- Endpoint: /api/decisions/{decision_id}/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "content": "Updated markdown content"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Decision updated successfully",
  "data": {
    "decision": {
      "id": "523f9561-355f-48bc-9058-e0d5ecf7ec16",
      "content": "Updated markdown content"
    }
  },
  "errors": null
}
```

### 17. Delete Decision

- Endpoint: /api/decisions/{decision_id}/
- Method: DELETE
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Decision deleted successfully",
  "data": {},
  "errors": null
}
```

### 18. Add Decision Mention

- Endpoint: /api/decisions/{decision_id}/mentions/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "user_id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Decision mention added successfully",
  "data": {
    "mention": {
      "id": "cf6f74d7-f58b-46e9-b727-67e102575578",
      "decision": "523f9561-355f-48bc-9058-e0d5ecf7ec16",
      "user": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
    }
  },
  "errors": null
}
```

## Task APIs

### 19. Create Task

- Endpoint: /api/tasks/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "title": "Build task API",
  "description": "Create REST endpoints",
  "status": "todo",
  "category": "backend",
  "priority": "high",
  "assignee_ids": [
    "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
  ],
  "due_date": "2026-04-14T10:00:00Z"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Task created successfully",
  "data": {
    "task": {
      "id": "613f68f7-40c3-4943-b2af-a77b21192f68",
      "title": "Build task API",
      "status": "todo"
    }
  },
  "errors": null
}
```

### 20. List Tasks

- Endpoint: /api/tasks/?status=todo
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task list fetched successfully",
  "data": {
    "tasks": []
  },
  "errors": null
}
```

### 21. Get Task

- Endpoint: /api/tasks/{task_id}/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task fetched successfully",
  "data": {
    "task": {
      "id": "613f68f7-40c3-4943-b2af-a77b21192f68",
      "title": "Build task API"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Task not found",
  "data": {},
  "errors": {
    "code": "ERR_TASK_NOT_FOUND"
  }
}
```

### 22. Update Task

- Endpoint: /api/tasks/{task_id}/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "status": "in_progress"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task updated successfully",
  "data": {
    "task": {
      "id": "613f68f7-40c3-4943-b2af-a77b21192f68",
      "status": "in_progress"
    }
  },
  "errors": null
}
```

### 23. Delete Task

- Endpoint: /api/tasks/{task_id}/
- Method: DELETE
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task deleted successfully",
  "data": {},
  "errors": null
}
```

### 24. List Subtasks

- Endpoint: /api/tasks/{task_id}/subtasks/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Subtask list fetched successfully",
  "data": {
    "subtasks": []
  },
  "errors": null
}
```

### 25. Create Subtask

- Endpoint: /api/tasks/{task_id}/subtasks/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "title": "Write serializers"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Subtask created successfully",
  "data": {
    "subtask": {
      "id": "eebf92f7-2fa2-4832-a8ac-6f00f1416673",
      "task": "613f68f7-40c3-4943-b2af-a77b21192f68",
      "title": "Write serializers",
      "is_completed": false
    }
  },
  "errors": null
}
```

### 26. Update Subtask

- Endpoint: /api/tasks/subtasks/{subtask_id}/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "is_completed": true
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Subtask updated successfully",
  "data": {
    "subtask": {
      "id": "eebf92f7-2fa2-4832-a8ac-6f00f1416673",
      "is_completed": true
    }
  },
  "errors": null
}
```

### 27. Delete Subtask

- Endpoint: /api/tasks/subtasks/{subtask_id}/
- Method: DELETE
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Subtask deleted successfully",
  "data": {},
  "errors": null
}
```

### 28. List Task Comments

- Endpoint: /api/tasks/{task_id}/comments/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task comment list fetched successfully",
  "data": {
    "comments": []
  },
  "errors": null
}
```

### 29. Add Task Comment

- Endpoint: /api/tasks/{task_id}/comments/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "content": "Looks good"
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Task comment added successfully",
  "data": {
    "comment": {
      "id": "66371bc2-98e4-40f2-8139-764ce5f9fbf8",
      "task": "613f68f7-40c3-4943-b2af-a77b21192f68",
      "created_by": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
      "content": "Looks good"
    }
  },
  "errors": null
}
```

### 30. List Task Blockers

- Endpoint: /api/tasks/{task_id}/blockers/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task blocker fetched successfully",
  "data": {
    "blockers": []
  },
  "errors": null
}
```

### 31. Set Task Blocker

- Endpoint: /api/tasks/{task_id}/blockers/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body (task blocker):

```json
{
  "blocker_type": "task",
  "blocker_task_id": "35f88b54-cd1f-4604-b39c-10f9f07b6b89",
  "blocker_note": "Waiting on dependency"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Task blocker updated successfully",
  "data": {
    "blockers": [
      {
        "type": "task",
        "blocker_task": {
          "id": "35f88b54-cd1f-4604-b39c-10f9f07b6b89",
          "title": "Implement auth",
          "status": "todo"
        },
        "blocker_note": "Waiting on dependency"
      }
    ]
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Blocker task cannot be same as task",
  "data": {},
  "errors": {
    "code": "ERR_BLOCKER_TASK_SELF"
  }
}
```

## Chat APIs

### 32. Create Channel

- Endpoint: /api/chat/channels/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "name": "Backend",
  "type": "channel",
  "member_ids": [
    "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
  ]
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Channel created successfully",
  "data": {
    "channel": {
      "id": "bb05f390-495b-437e-a6a3-6ab5de97e1f3",
      "name": "Backend",
      "type": "channel"
    }
  },
  "errors": null
}
```

### 33. List Channels

- Endpoint: /api/chat/channels/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Channel list fetched successfully",
  "data": {
    "channels": []
  },
  "errors": null
}
```

### 34. Create Message

- Endpoint: /api/chat/messages/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "channel_id": "bb05f390-495b-437e-a6a3-6ab5de97e1f3",
  "content": "Hey team",
  "thread_parent_id": null,
  "tag_user_ids": [
    "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776"
  ]
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Message created successfully",
  "data": {
    "message": {
      "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
      "chat_room": "bb05f390-495b-437e-a6a3-6ab5de97e1f3",
      "content": "Hey team"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Chat room not found",
  "data": {},
  "errors": {
    "code": "ERR_CHAT_ROOM_NOT_FOUND"
  }
}
```

### 35. List Messages

- Endpoint: /api/chat/messages/?channel_id={channel_id}
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Message list fetched successfully",
  "data": {
    "messages": []
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "channel_id query parameter is required",
  "data": {},
  "errors": {
    "channel_id": [
      "This field is required."
    ]
  }
}
```

### 36. Update Message

- Endpoint: /api/chat/messages/{message_id}/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "content": "Updated message",
  "tag_user_ids": []
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Message updated successfully",
  "data": {
    "message": {
      "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
      "content": "Updated message"
    }
  },
  "errors": null
}
```

### 37. Delete Message

- Endpoint: /api/chat/messages/{message_id}/
- Method: DELETE
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Message deleted successfully",
  "data": {},
  "errors": null
}
```

### 38. Create Thread View

- Endpoint: /api/chat/threads/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "parent_message_id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Thread created successfully",
  "data": {
    "thread": {
      "parent_message": {
        "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
        "content": "Parent message"
      },
      "replies": []
    }
  },
  "errors": null
}
```

### 39. Get Thread

- Endpoint: /api/chat/threads/{message_id}/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Thread fetched successfully",
  "data": {
    "thread": {
      "parent_message": {
        "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
        "content": "Parent message"
      },
      "replies": []
    }
  },
  "errors": null
}
```

## WebSocket APIs

### 40. Task Stream WebSocket

- Endpoint: /ws/tasks/
- Method: WS
- Auth: As configured in ASGI middleware stack

Connect Success Event:

```json
{
  "type": "connection_established",
  "data": {
    "message": "connected to tasks stream"
  }
}
```

Client Ping:

```json
{
  "type": "ping"
}
```

Server Pong:

```json
{
  "type": "pong",
  "data": {
    "message": "alive"
  }
}
```

Task Event Example:

```json
{
  "type": "task_created",
  "data": {
    "id": "613f68f7-40c3-4943-b2af-a77b21192f68",
    "title": "Build task API",
    "status": "todo"
  }
}
```

Other Server Event Types:

- task_updated
- task_deleted
- subtask_created
- subtask_updated
- subtask_deleted
- comment_added
- task_blocker_updated

### 41. Chat Room WebSocket

- Endpoint: /ws/chat/{room_id}/
- Method: WS
- Auth: Required for send_message

Connect Success Event:

```json
{
  "type": "connection_established",
  "data": {
    "message": "connected to chat stream",
    "room_id": "bb05f390-495b-437e-a6a3-6ab5de97e1f3"
  }
}
```

Client Ping:

```json
{
  "type": "ping"
}
```

Server Pong:

```json
{
  "type": "pong",
  "data": {
    "message": "alive"
  }
}
```

Client Send Message:

```json
{
  "type": "send_message",
  "data": {
    "content": "Hello realtime",
    "thread_parent_id": null,
    "tags": []
  }
}
```

Server Send Ack:

```json
{
  "type": "send_ack",
  "data": {
    "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
    "content": "Hello realtime",
    "chat_room": "bb05f390-495b-437e-a6a3-6ab5de97e1f3"
  }
}
```

Broadcast Event Examples:

```json
{
  "type": "new_message",
  "data": {
    "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
    "chat_room": "bb05f390-495b-437e-a6a3-6ab5de97e1f3",
    "sender": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
    "content": "Hello realtime",
    "thread_parent": null,
    "tagged_users": []
  }
}
```

```json
{
  "type": "message_updated",
  "data": {
    "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
    "chat_room": "bb05f390-495b-437e-a6a3-6ab5de97e1f3",
    "sender": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
    "content": "Updated message",
    "thread_parent": null,
    "tagged_users": []
  }
}
```

```json
{
  "type": "message_deleted",
  "data": {
    "id": "3bb0a47b-f48c-46bf-b1c5-e658d65d57e7",
    "chat_room": "bb05f390-495b-437e-a6a3-6ab5de97e1f3"
  }
}
```

## Newly Added APIs

### 42. Refresh Token

- Endpoint: /api/auth/refresh/
- Method: POST
- Auth: No

Headers:

```http
Content-Type: application/json
```

Request Body:

```json
{
  "refresh": "jwt_refresh_token"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "token": {
      "access": "new_jwt_access_token"
    }
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "Refresh token is invalid or expired",
  "data": {},
  "errors": {
    "code": "ERR_INVALID_REFRESH_TOKEN"
  }
}
```

### 43. Logout

- Endpoint: /api/auth/logout/
- Method: POST
- Auth: No

Headers:

```http
Content-Type: application/json
```

Request Body:

```json
{
  "refresh": "jwt_refresh_token"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Logout successful",
  "data": {},
  "errors": null
}
```

## Docs APIs

### 44. List Docs

- Endpoint: /api/docs/?folder=engineering&q=adr
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Doc list fetched successfully",
  "data": {
    "docs": []
  },
  "errors": null
}
```

### 45. Create Doc

- Endpoint: /api/docs/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "title": "Architecture ADR",
  "content": "Decision and tradeoffs",
  "folder": "engineering",
  "tags": ["adr", "backend"]
}
```

Success Response (201):

```json
{
  "success": true,
  "message": "Doc created successfully",
  "data": {
    "doc": {
      "id": "9f226613-83c4-4d3f-9690-7984eb8dafee",
      "title": "Architecture ADR",
      "folder": "engineering"
    }
  },
  "errors": null
}
```

### 46. Get Doc

- Endpoint: /api/docs/{doc_id}/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Doc fetched successfully",
  "data": {
    "doc": {
      "id": "9f226613-83c4-4d3f-9690-7984eb8dafee",
      "title": "Architecture ADR",
      "content": "Decision and tradeoffs"
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Document not found",
  "data": {},
  "errors": {
    "code": "ERR_DOC_NOT_FOUND"
  }
}
```

### 47. Update Doc

- Endpoint: /api/docs/{doc_id}/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "title": "Architecture ADR v2"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Doc updated successfully",
  "data": {
    "doc": {
      "id": "9f226613-83c4-4d3f-9690-7984eb8dafee",
      "title": "Architecture ADR v2"
    }
  },
  "errors": null
}
```

### 48. Delete Doc

- Endpoint: /api/docs/{doc_id}/
- Method: DELETE
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Doc deleted successfully",
  "data": {},
  "errors": null
}
```

### 49. Search Docs

- Endpoint: /api/docs/search/?q=architecture
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Doc search results fetched successfully",
  "data": {
    "docs": []
  },
  "errors": null
}
```

Failure Response (400):

```json
{
  "success": false,
  "message": "q query parameter is required",
  "data": {},
  "errors": {
    "code": "ERR_DOC_SEARCH_QUERY_REQUIRED"
  }
}
```

## People APIs

### 50. List People

- Endpoint: /api/people/?active=true&q=alice
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "People list fetched successfully",
  "data": {
    "people": []
  },
  "errors": null
}
```

### 51. Get Person

- Endpoint: /api/people/{user_id}/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Person fetched successfully",
  "data": {
    "person": {
      "id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
      "name": "Alice",
      "email": "alice@example.com",
      "notes": ""
    }
  },
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "User not found",
  "data": {},
  "errors": {
    "code": "ERR_USER_NOT_FOUND"
  }
}
```

### 52. Update Person Notes

- Endpoint: /api/people/{user_id}/notes/
- Method: PATCH
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request Body:

```json
{
  "notes": "Strong in backend architecture"
}
```

Success Response (200):

```json
{
  "success": true,
  "message": "Person notes updated successfully",
  "data": {
    "person": {
      "id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
      "notes": "Strong in backend architecture"
    }
  },
  "errors": null
}
```

### 53. List Presence

- Endpoint: /api/people/presence/
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Presence list fetched successfully",
  "data": {
    "presence": [
      {
        "user_id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
        "name": "Alice",
        "status": "active",
        "is_online": true,
        "last_seen": "2026-04-15T10:00:00Z"
      }
    ]
  },
  "errors": null
}
```

Screen note: use status and last_seen to render online indicators in the People screen.

### 54. Presence Heartbeat

- Endpoint: /api/people/presence/heartbeat/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Success Response (200):

```json
{
  "success": true,
  "message": "Presence updated successfully",
  "data": {
    "presence": {
      "user_id": "8e2e8f59-6e70-4e7e-9f6d-6bf4fcb81776",
      "name": "Alice",
      "status": "active",
      "is_online": true,
      "last_seen": "2026-04-15T10:00:00Z"
    }
  },
  "errors": null
}
```

## Screen Action Coverage

The following actions are already available through client methods and backend APIs, but their full keyboard-driven screen flows are still pending:

- Workspace create and update
- Team focus set
- Sprint create
- Decision create, update, delete, and mention actions
- Task update, delete, and subtask, comment, and blocker write actions
- Chat create channel and message update and delete actions
- Docs create, update, and delete actions
- People update notes
- People presence display for online status
- People presence heartbeat for online tracking

## Notification APIs

### 55. List Notifications

- Endpoint: /api/notifications/?unread_only=true
- Method: GET
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
```

Success Response (200):

```json
{
  "success": true,
  "message": "Notification list fetched successfully",
  "data": {
    "notifications": []
  },
  "errors": null
}
```

### 56. Mark Notification Read

- Endpoint: /api/notifications/{notification_id}/read/
- Method: POST
- Auth: Yes (Bearer)

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Success Response (200):

```json
{
  "success": true,
  "message": "Notification marked as read",
  "data": {},
  "errors": null
}
```

Failure Response (404):

```json
{
  "success": false,
  "message": "Notification not found",
  "data": {},
  "errors": {
    "code": "ERR_NOTIFICATION_NOT_FOUND"
  }
}
```

## Endpoint Coverage Summary

- Total endpoint samples included: 56
- REST endpoints covered: 54
- WebSocket routes covered: 2

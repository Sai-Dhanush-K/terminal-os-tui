# Data Sync & Local-First Architecture

## 1\. Overview

Terminal OS follows a **local-first architecture with backend as the source of truth**.

The system is designed to:

- Provide **instant UI response using local data**
- Keep data **eventually consistent with backend**
- Work smoothly with intermittent connectivity
- Be scalable for future AI integration

---

## 2\. Core Principles

### 2.1 Backend as Source of Truth

- All authoritative data is stored in the backend.
- No critical business logic depends on local storage.

### 2.2 Local SQLite as Cache

- Each client maintains a local SQLite database.
- This database is a **read-optimized cache**, not the source of truth.
- It enables fast rendering and offline viewing.

### 2.3 Stale-While-Revalidate Strategy

- UI always loads from local cache first.
- Background sync updates data asynchronously.

---

## 3\. High-Level Architecture

```
[TUI Client]
    ↓
[Local SQLite DB]  ←→  [Backend API (Django)]
                         ↓
                    [Main Database]
```

---

## 4\. Data Flow

### 4.1 Read Flow (UI Rendering)

1.  User opens a screen (e.g., Decisions)
2.  TUI queries local SQLite:
    
    ```
    SELECT * FROM decisions;
    ```
    
3.  UI renders immediately using cached data

---

### 4.2 Background Sync Flow

After rendering:

1.  Client calls API:
    
    ```
    GET /decisions?updated_after=<last_sync_time>
    ```
    
2.  Backend returns:
    - New records
    - Updated records
    - Soft-deleted records
3.  Client updates local SQLite:
    - Insert new rows
    - Update existing rows
    - Remove deleted rows
4.  UI refreshes automatically

---

### 4.3 Write Flow (Create / Update / Delete)

#### Create Example (Task)

1.  User creates task in TUI
2.  API call:
    
    ```
    POST /tasks/
    ```
    
3.  Backend saves and returns created object
4.  Client inserts into SQLite
5.  UI updates instantly

---

#### Update Example

1.  User edits task
2.  API call:
    
    ```
    PATCH /tasks/{id}
    ```
    
3.  Backend updates and returns updated object
4.  Client updates local SQLite

---

#### Delete Example (Soft Delete)

1.  User deletes task
2.  API call:
    
    ```
    DELETE /tasks/{id}
    ```
    
3.  Backend marks:
    
    ```
    is_deleted = true
    updated_at = now
    ```
    
4.  During next sync:
    - Client receives deleted record
    - Removes it from local SQLite

---

## 5\. Sync Strategy

### 5.1 Incremental Sync

All models include:

- `updated_at`

Client stores:

```
last_sync_time per entity
```

API usage:

```
GET /tasks?updated_after=<timestamp>
```

---

### 5.2 Local Sync State Table

```
SyncState
- key (tasks, messages, decisions, etc.)
- last_sync_time
```

---

### 5.3 Upsert Strategy

All updates to SQLite must use:

```
INSERT OR REPLACE
```

This ensures:

- No duplicates
- Consistent state

---

## 6\. Deletion Strategy

### 6.1 Soft Delete (Recommended)

Backend:

```
is_deleted = true
updated_at = now
```

Client:

```
IF is_deleted:
    DELETE FROM local_db
```

---

## 7\. UI Behavior

### 7.1 Immediate Rendering

- UI must **never wait for API**
- Always render from local SQLite first

---

### 7.2 Reactive Updates

After sync:

- UI should refresh automatically
- Either:
    - Trigger screen reload
    - Use state-based re-rendering

---

## 8\. Responsibilities

### Backend

- Data persistence
- Validation
- Business logic
- Incremental sync APIs

---

### Client (TUI)

- API communication
- Local caching
- UI rendering
- Sync management

---

## 9\. Error Handling Strategy

- API failures should not break UI
- Show cached data even if backend fails
- Retry sync periodically or on user action

---

## 10\. Non-Goals (MVP)

- No conflict resolution (no offline edits)
- No real-time sync for all modules
- No complex merge logic

---

## 11\. Future Enhancements

- WebSocket-based live updates
- Offline editing with conflict resolution
- AI context layer using full local cache
- Multi-workspace support
- Git-based decision versioning

---

## 12\. Key Design Advantages

- Fast UI (no loading delays)
- Resilient to network issues
- Scalable for AI features
- Clean separation of concerns

---

## 13\. Mental Model

```
Backend DB = Source of Truth
Local SQLite = Cache
TUI = Renderer + Sync Client
```

---

## 14\. Summary

This architecture ensures:

- Speed (local reads)
- Consistency (backend authority)
- Simplicity (no complex sync logic)
- Extensibility (future AI + real-time support)

---
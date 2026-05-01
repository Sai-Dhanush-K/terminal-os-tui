# Screen: Chat / Channel

**Type: Screen** — full terminal. Previous content replaced.

## Purpose

Full-screen conversation view for a channel. Real-time, keyboard-driven, distraction-free. Every message is a potential future task, decision, or doc — the design makes capturing those things frictionless without leaving the conversation.

---

## Layout

```
← home  /  #eng                                        2 unread in #general
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


  alice   Tue 10:42am
  just pushed the auth timeout fix, should be good now

  you   Tue 10:44am
  nice. @bob can you review before EOD?

  bob   Tue 10:45am
  on it

  ── new messages ──────────────────────────────────────────────────

  alice   Tue 11:02am
  also we need to decide on the caching approach before we go further
  redis or in-memory? i'm leaning redis for persistence across deploys
                                                          [D] log  [T] task

  bob   Tue 11:08am
  agreed on redis. in-memory dies on every deploy
  ↳ 2 replies                                              → to expand




━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  > _
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Elements

### Navigation Line

```
← home  /  #eng                                        2 unread in #general
```

`Esc` → home. Current channel shown. Unread count for other channels shown only when non-zero.

---

### Message Format

```
  author   timestamp
  message content
```

Author + timestamp on line 1 (dim). Content on line 2 (full brightness). The separation makes scanning fast — your eye catches authors naturally.

**Timestamp format:** `10:42am` (today) · `Tue 10:42am` (this week) · `Feb 19 10:42am` (older).

**Mentions:** `@bob` renders highlighted.

**Code blocks** render with a box:

```
  alice   11:15am
  here's the config:

  ┌────────────────────────┐
  │ redis:                 │
  │   host: localhost      │
  │   port: 6379           │
  └────────────────────────┘
```

---

### Contextual Action Hints

```
  alice   Tue 11:02am
  also we need to decide on the caching approach...
                                                          [D] log  [T] task
```

Appear on messages where the app detects a likely decision or actionable item. Dim, unobtrusive. Both `[D]` and `[T]` open overlays — you never leave the channel.

---

### Thread Indicator

```
  bob   Tue 11:08am
  agreed on redis
  ↳ 2 replies                                              → to expand
```

`→` or `Enter` expands the thread as an **inline overlay** within the channel view.

---

### Input Line

```
  > _
```

Always visible. Expands upward as you type (max 5 lines). `Enter` sends. `Ctrl+Enter` for newlines within message.

Mention suggestions float above the input:

```
  ┌──────────────┐
  │  @alice      │
  │  @bob        │
  └──────────────┘
  > @b_
```

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | scroll messages | —   |
| `i` or start typing | enter insert mode | —   |
| `Enter` on message | expand thread (if has replies) | overlay |
| `→` | expand thread of selected message | overlay |
| `D` | log selected message as decision | overlay |
| `T` | create task from selected message | overlay |
| `Enter` on a name | person quick-view | overlay |
| `e` on your message | edit message (inline) | overlay |
| `[` / `]` | jump to prev / next channel with unreads | screen |
| `Esc` | go home | screen |
| `Ctrl+K` | command palette | overlay |
| `/` | search this channel | overlay |
| `<leader>a` | toggle AI pane | overlay |
| `g g` | jump to top of history | —   |
| `G` | jump to bottom (most recent) | —   |

---

## Overlays That Appear On This Screen

### Thread Expansion (inline overlay)

`→` or `Enter` on a message with replies. Opens inline — the parent message stays at the top, replies expand below it. The rest of the channel scrolls away.

```
  bob   Tue 11:08am
  agreed on redis. in-memory dies on every deploy

  ┌── thread ────────────────────────────────────────────────────────
  │
  │  carol   11:12am
  │  what about memory overhead? redis adds another service
  │
  │  bob   11:14am
  │  worth it. we'll need it for rate limiting anyway
  │
  │  > reply in thread _
  │
  └──────────────────────────────────────────────────────────────────
```

`Esc` collapses thread. You're back in the channel with the parent message selected.

---

### Decision Capture Overlay

Triggered by `D` on a selected message or the `[D] log` hint. Floats over the lower half of the screen. Thread context visible behind it (dimmed).

```
┌─ log decision · from #eng ──────────────────────────────────────────┐
│                                                                      │
│  ┌── thread context ─────────────────────────────────────────────┐  │
│  │  alice 11:02am  we need to decide on caching — redis or mem?  │  │
│  │  bob   11:08am  agreed on redis. in-memory dies on deploy      │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  title       > Use Redis for session caching_                        │
│  summary     > chosen over in-memory for persistence across deploys  │
│  rationale   > _                                                     │
│  alternatives> in-memory (rejected)_                                 │
│  tags        > #architecture_                                        │
│  made by     > alice, you        (auto-filled from thread)           │
│                                                                      │
│  [Enter] log it · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

On submit: overlay closes, a confirmation appears in the thread:

```
  ── decision logged ───────────────────────────────────────────────
  ✓  "Use Redis for session caching"         [→] view in decisions
```

Then disappears after 4 seconds.

---

### Task Creation Overlay

Triggered by `T` on a selected message or the `[T] task` hint. Floats over the bottom of the screen.

```
┌─ new task · linked to #eng thread ──────────────────────────────────┐
│                                                                      │
│  title     > _                                                       │
│  assign to > _           Tab to cycle: you · alice · bob · carol    │
│  priority  > medium      Tab to cycle: low · medium · high           │
│  due date  > _           optional                                    │
│                                                                      │
│  ↳ will link to this thread automatically                            │
│                                                                      │
│  [Enter] create · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

On submit: overlay closes. A dim confirmation appears briefly:

```
  ✓ task created: "fix login timeout bug"       [→] view in tasks
```

---

### Person Quick-View Overlay

Triggered by `Enter` on a name or @mention in chat. A compact card floats on the right side of the screen.

```
                    ┌─ @alice ──────────────────────────────────────┐
                    │  ● active · last: #eng 45m ago                │
                    │                                               │
                    │  today     finishing Redis implementation      │
                    │  blockers  —                                  │
                    │                                               │
                    │  open tasks                                   │
                    │  ▶ fix login timeout bug       in progress    │
                    │  ○ write API docs               todo · due fri│
                    │                                               │
                    │  [m] message · [Enter] full view · [Esc] close│
                    └───────────────────────────────────────────────┘
```

`Esc` dismisses, back to channel.  
`Enter` navigates to full **Person Context screen**.  
`m` opens a DM thread with alice (navigates to **Channel screen** for DM).

---

### Message Edit (inline overlay)

`e` on one of your messages. The message content is replaced with an editable input in place:

```
  you   Tue 10:44am
  ┌──────────────────────────────────────────────────────────────────┐
  │ nice. @bob can you review before EOD?_                           │
  │                                            [Enter] save [Esc] cancel│
  └──────────────────────────────────────────────────────────────────┘
```

On save: the message updates with a dim `(edited)` tag. On `Esc`: cancelled, original message restored.

---

### AI Pane Overlay

`<leader>a` from anywhere in the channel. Slides up from the bottom, takes ~40% of screen height. Channel content shrinks above it.

See full spec in `06_ai_pane.md`.

---

## States

### Typing indicator

```
  alice is typing...
```

Above the input line. Disappears after 3s of inactivity.

### Empty channel

```
  #product was created by you on Feb 20.
  start the conversation.

  > _
```

### Disconnected

Input dims:

```
  ○ reconnecting — messages will queue and send on reconnect
```
# Screen: Situation (Home)

**Type: Screen** — the root. Every navigation path leads back here.

## Purpose

The first thing you see when you open the app. A live situation report — not a dashboard, not a feed. The app's answer to: _what is happening right now, what needs me, what has changed since I was last here._

---

## Layout

```
Mon Feb 20  10:47am                                              @arjun
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


  THE TEAM
  ──────────────────────────────────────────────────────────────────
  ●  alice     fixing auth timeout bug                 #eng · 2h ago
  ●  bob       blocked — waiting on AWS credentials         needs you
  ○  carol     away
  ▸  you       not set yet                                    [f] set


  NEEDS ATTENTION                                            3 items
  ──────────────────────────────────────────────────────────────────
  →  bob is blocked on something you can unblock
  →  decision discussed in #eng yesterday — not logged yet
  →  task "set up staging env" has had no update in 4 days


  SINCE YOU WERE LAST HERE                              2h 14m ago
  ──────────────────────────────────────────────────────────────────
     alice logged: Redis for session caching           decision · 2h
     bob shipped: API endpoint refactor               focus · yesterday
     3 new messages in #eng                          last: alice, 45m




━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Sections

### Header (1 line)

Left: current day and time — updates every minute.  
Right: your handle.

---

### THE TEAM

Every workspace member and their current status derived from their most recent focus entry + real-time presence.

| Element | Meaning |
| --- | --- |
| `●` | active in the app right now |
| `○` | away or not active |
| Status text | from today's focus entry |
| `#eng · 2h ago` | last active channel and when |
| `needs you` | their blocker involves you specifically |
| `not set yet` | you haven't submitted focus today |
| `[f] set` | inline shortcut — opens Focus Submission overlay |

**Interactions:**

`Enter` on a team member → opens **Person Context screen** (full screen).  
`Enter` on `[f] set` → opens **Focus Submission overlay** (stays on this screen).

---

### NEEDS ATTENTION

The app decides what goes here. Not everything — only things genuinely stuck or at risk of falling through.

What qualifies:

- A team member is blocked and you are the likely unblocked
- A conversation contains language suggesting an unlogged decision
- A task has had no update for more than N days (default: 4)
- Someone's focus mentions a blocker matching a task you own
- A thread ended without a task or decision created from it

What does not qualify:

- Unread messages (those go in SINCE YOU WERE LAST HERE)
- Low priority tasks simply sitting in todo
- General activity that doesn't require your action

**Interactions:**

`Enter` on a blocked team member → opens **Thread Peek overlay** of their blocking thread (if one exists), or **Person Context screen**.  
`Enter` on an unlogged decision → opens **Decision Capture overlay** pre-filled with the relevant thread.  
`Enter` on a stale task → opens **Task Detail overlay**.

---

### SINCE YOU WERE LAST HERE

Chronological summary of what moved while you were away. Filtered to things worth knowing — decisions, focus submissions, channel activity summaries, status changes.

**Interactions:**

`Enter` on a decision → opens **Decision Detail overlay**.  
`Enter` on a focus entry → opens **Focus Detail overlay**.  
`Enter` on a channel activity line → navigates to that **Channel screen**.

---

### Presence Bar (bottom, always visible)

```
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

Left: all members with live presence dots.  
Right: shortcut reminders. Navigate via keybindings, not by selecting these labels.

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | move selection through items | —   |
| `Enter` | open selected item | screen or overlay (depends on item) |
| `f` | open focus submission | overlay |
| `Ctrl+K` | command palette | overlay |
| `/` | search across workspace | overlay |
| `<leader>a` | toggle AI pane | overlay |
| `r` | manually refresh | —   |

---

## Overlays That Appear On This Screen

### Focus Submission Overlay

Triggered by `[f] set` or pressing `f` when focus is not submitted.

```
┌─ your focus · Mon Feb 20 ───────────────────────────────────────────┐
│                                                                      │
│  shipped    > _                                                      │
│             what did you complete since yesterday?                   │
│                                                                      │
│  today      > _                                                      │
│             what are you focusing on today?                          │
│                                                                      │
│  blockers   > _                                                      │
│             anything slowing you down? leave blank if none.          │
│                                                                      │
│  [Enter] submit · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

Floats over the bottom third of the situation screen. Rest of screen dimmed but visible. On submit: closes, your entry appears in THE TEAM section with `✓`.

### Decision Capture Overlay

Triggered when you press `Enter` on an unlogged decision in NEEDS ATTENTION.  
See full spec in `04_decisions.md`.

### Task Detail Overlay

Triggered when you press `Enter` on a stale task in NEEDS ATTENTION.  
See full spec in `03_tasks.md`.

### Notification Flag

Appears top-right automatically when the app detects something needs attention between refreshes.

```
                         ┌─────────────────────────────┐
                         │  → alice logged a decision   │
                         │    Redis for session caching │
                         │                  [Esc] close │
                         └─────────────────────────────┘
```

Auto-dismisses after 8 seconds. `Esc` to dismiss immediately.

---

## States

### Nothing needs attention

```
  NEEDS ATTENTION
  ──────────────────────────────────────────────────────────────────
  ✓  nothing needs your attention right now
```

Explicitly shown as clear. Feels good.

### Disconnected

`●` in the header becomes `○`. One dim line appears:

```
  ○ disconnected — trying to reconnect
```

No modal. Last known state stays visible.

### New workspace (empty)

```
  THE TEAM
  ──────────────────────────────────────────────────────────────────
  ▸  you      not set yet                                    [f] set

  NEEDS ATTENTION
  ──────────────────────────────────────────────────────────────────
  →  invite your team · :invite email@example.com

  SINCE YOU WERE LAST HERE
  ──────────────────────────────────────────────────────────────────
     nothing yet
```
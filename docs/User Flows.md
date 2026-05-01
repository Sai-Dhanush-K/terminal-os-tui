# User Flows

This document maps the primary user flows through Terminal OS. Flowcharts show both navigation paths and the key interaction sequences.

---

## Flow 1: Morning Startup

The first thing a user does when they open the app.

```
┌─────────────────────────────────────────────────────────────────┐
│                       OPEN TERMINAL OS                          │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
                    ┌─────────────────────┐
                    │   SITUATION screen  │  ← default landing
                    │   (auto on launch)  │
                    └──────────┬──────────┘
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                    ▼
  THE TEAM panel         ACTIVITY FEED         NEEDS ATTENTION
  "who's online?"        "what changed         "anything blocked
  Tab to focus           since I was           or overdue?"
  j/k to scroll          last here?"           (always visible,
                         (j/k to scroll)        no interaction)
          │                    │
          └─────────┬──────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Everything looks ok? │
        └───────┬───────────────┘
                │
        ┌───────┴──────────┐
        │ Yes              │ No — blocked task
        ▼                  ▼
  Go set focus       Press → to open
  <leader>f          Thread Peek overlay
                     Read context, Esc to close
                     Then <leader>t to go fix it
```

---

## Flow 2: Navigation Model

How the user moves between all parts of the app.

```
                     ┌──────────────────────────────────────┐
                     │          ANYWHERE IN THE APP         │
                     └────────┬──────────────┬──────────────┘
                              │              │
                    Ctrl+K    │              │  <leader> + key
                              ▼              ▼
               ┌──────────────────┐   ┌──────────────────────────┐
               │ COMMAND PALETTE  │   │     LEADER SHORTCUTS      │
               │ fuzzy search     │   │  h → Situation            │
               │ type to filter   │   │  c → Chat                 │
               │ j/k to move      │   │  t → Tasks                │
               │ Enter to go      │   │  d → Decisions            │
               └────────┬─────────┘   │  f → Focus                │
                        │             │  D → Docs                 │
                        │             │  w → Workspace Context    │
                        │             │  p → People               │
                        │             │  a → AI Ghost (overlay)   │
                        │             └──────────────┬────────────┘
                        └──────────────────┬─────────┘
                                           │
                                           ▼
                          ┌────────────────────────────┐
                          │         SCREENS            │
                          │  (full terminal takeover)  │
                          │                            │
                          │  Situation  Chat  Tasks    │
                          │  Decisions  Focus  Docs    │
                          │  Context    People         │
                          └────────────────────────────┘
                                    │       │
                          Esc       │       │  <leader>h
                     ───────────────┘       └────────────────
                     go back one                jump directly
                     screen                     to Situation


OVERLAYS (float on top of any screen — Esc always returns you)
─────────────────────────────────────────────────────────────
  Ctrl+K  → Command Palette      centered modal
  Ctrl+A  → AI Ghost             centered modal
  →       → Thread Peek          right-side drawer
```

---

## Flow 3: Daily Focus Submission

The standup equivalent. Happens once per morning.

```
┌──────────────┐    <leader>f     ┌────────────────────────┐
│  Any screen  │ ──────────────►  │    FOCUS screen        │
└──────────────┘                  │                        │
                                  │  Your Focus Today      │
                                  │  ┌──────────────────┐  │
                                  │  │ (empty / old)    │  │
                                  │  └──────────────────┘  │
                                  │  [i to edit]           │
                                  └─────────────┬──────────┘
                                                │
                                         press  i
                                                │
                                                ▼
                                  ┌─────────────────────────┐
                                  │  INSERT mode            │
                                  │  ┌───────────────────┐  │
                                  │  │ > type focus text_│  │
                                  │  └───────────────────┘  │
                                  └─────────────┬───────────┘
                                                │
                                       press  Esc
                                                │
                                                ▼
                                  ┌─────────────────────────┐
                                  │  NORMAL mode            │
                                  │  Focus saved locally    │
                                  │                         │
                                  │  ● alice  [focus text]  │
                                  │  ● bob    [focus text]  │
                                  │  ● you    [focus text]  │◄ your entry now shows
                                  │  ○ charlie (not set)    │
                                  └─────────────────────────┘
                                                │
                                  (future) synced to backend
                                  → published to Redis Stream
                                  → AI layer reads it
```

---

## Flow 4: Chat → Decision Capture

The core linkage flow. A decision is born in a chat thread.

```
┌───────────────┐   <leader>c   ┌────────────────────────────┐
│  Situation    │ ────────────► │         CHAT screen        │
└───────────────┘               │                            │
                                │  CHANNELS      #eng        │
                                │  #general   ──────────     │
                                │  #eng  ◄    10:30 @alice   │
                                │  #backend    "We should    │
                                │             switch to Go   │
                                │             for the TUI"   │
                                │                            │
                                │             10:32 @bob     │
                                │             "Agreed. Let   │
                                │             me log that."  │
                                └────────────────┬───────────┘
                                                 │
                                          press  D  (on message)
                                          [future — overlay]
                                                 │
                                                 ▼
                                  ┌──────────────────────────┐
                                  │  DECISION CAPTURE overlay│
                                  │                          │
                                  │  Title   [           ]   │
                                  │  Context [           ]   │
                                  │  Source  #eng · 10:30    │◄ auto-filled
                                  │  Author  @bob            │◄ auto-filled
                                  │                          │
                                  │  [Enter] Log  [Esc] Skip │
                                  └──────────────┬───────────┘
                                                 │
                                         press  Enter
                                                 │
                                                 ▼
                                  ┌──────────────────────────┐
                                  │  Back to CHAT screen     │
                                  │  (exact position)        │
                                  │                          │
                                  │  Decision logged in      │
                                  │  DECISIONS screen +      │
                                  │  thread link preserved   │
                                  └──────────────────────────┘
```

---

## Flow 5: Task Management

Creating a task, linking it, tracking it to done.

```
<leader>t
    │
    ▼
TASKS screen
│
├── j/k ──► move cursor through list
│
├── Tab ──► switch to DETAIL panel
│           (see full task: desc, decision link, thread link)
│
├── → ───► open THREAD PEEK (right drawer)
│           read source conversation
│           Esc to close, back to tasks
│
└── n ───► [future] NEW TASK overlay
            │
            ├─ fill: title, assignee, priority, due
            ├─ link to decision (optional)
            ├─ Enter to save
            └─ Esc to cancel


TASK STATUS TRANSITIONS
───────────────────────
       Todo
        │
        │  (assign + start)
        ▼
   In Progress
        │
   ┌────┴────┐
   │         │
   ▼         ▼
Blocked     Done
   │
   │  (unblock)
   └──► In Progress ──► Done


BLOCKED TASK — full resolution flow
────────────────────────────────────
NEEDS ATTENTION (Situation screen)
    [!] Blocked: Fix WebSocket Retry
         │
         ▼
  <leader>t → select task → Tab to detail
         │
         ▼
  See: "Source Thread → #backend · 10:30"
         │
         ▼
  Press →  → Thread Peek opens
  Read the context, understand the block
         │
         ▼
  Esc → back to task
         │
         ▼
  [future] e → edit task, change status
  → "In Progress"
```

---

## Flow 6: AI Ghost — Context-Aware Interaction

The AI Ghost knows where you are and what you're looking at.

```
                  ┌─────────────────────────────────────┐
                  │  User is on TASKS screen             │
                  │  cursor on: "Fix WebSocket Retry"    │
                  └──────────────────┬──────────────────┘
                                     │
                              press  Ctrl+A
                                     │
                                     ▼
                   ┌─────────────────────────────────────┐
                   │  AI GHOST overlay opens             │
                   │                                     │
                   │  ctx: Task · Fix WebSocket Retry    │◄ auto-set
                   │  ──────────────────────────────     │
                   │  > _                                │
                   │  [Enter] Ask  [Esc] Dismiss         │
                   └──────────────────┬──────────────────┘
                                      │
                              type query + Enter
                                      │
                                      ▼
                   ┌─────────────────────────────────────┐
                   │  State 1: THINKING                  │
                   │  ✦ Analyzing workspace context...  │
                   │  [Enter] Continue                   │
                   └──────────────────┬──────────────────┘
                                      │
                              press  Enter
                                      │
                                      ▼
                   ┌─────────────────────────────────────┐
                   │  State 2: RESULT                    │
                   │                                     │
                   │  · @alice is blocked on t1          │
                   │  · relates to Redis decision (d3)   │
                   │  · suggested: add backoff in ws.go  │
                   │                                     │
                   │  [A] Yes   [B] No   [Esc] Dismiss   │
                   └──────────────────┬──────────────────┘
                                      │
                            ┌─────────┴─────────┐
                            │ A                 │ Esc
                            ▼                   ▼
                  Action confirmed         Back to TASKS
                  (future: creates         exact position
                   task / logs decision)   preserved
```

---

## Flow 7: Full Day-in-the-Life

End-to-end sequence a typical team member follows.

```
09:00  OPEN APP
         │
         ▼
       Situation ──► scan team status + activity feed
         │
         ▼
09:05  Focus  (<leader>f)
         ├─ read teammates' focus
         └─ set your own  (i → type → Esc)
         │
         ▼
09:10  Tasks  (<leader>t)
         ├─ check your open tasks
         ├─ pick something to start
         └─ mark in-progress  [future: e → edit status]
         │
         ▼
10:30  Chat  (<leader>c)
         ├─ read #eng thread
         ├─ reply  (i → type → Enter)
         ├─ see decision discussed in thread
         └─ D on message → log it as decision
         │
         ▼
10:45  Decisions  (<leader>d)
         ├─ confirm decision was logged
         ├─ read context + alternatives
         └─ → to peek the source thread
         │
         ▼
11:00  Docs  (<leader>D)
         ├─ look up architecture doc
         └─ j/k in tree → preview on right
         │
         ▼
14:00  AI Ghost  (Ctrl+A on any screen)
         ├─ ask about a blocked task
         └─ get suggestions with [A]/[B] actions
         │
         ▼
17:00  Situation  (Esc or <leader>h)
         └─ end-of-day check:
            NEEDS ATTENTION — anything left?
            TEAM FOCUS — everyone wrapped up?
```

---

## Key Design Rule

```
< 60 seconds of interaction?   →  OVERLAY  (stays on current screen)
Going somewhere to stay?       →  SCREEN   (full terminal takeover)

Screens:   Situation · Chat · Tasks · Decisions
           Focus · Docs · Workspace Context · People

Overlays:  Command Palette · AI Ghost · Thread Peek
           Task Creation · Decision Capture · Person Quick-View
```

The core product loop is: **Situation → Focus → Chat → Tasks/Decisions → AI** — and `→` (thread peek) is the connective tissue that links artifacts back to their conversational origin without losing your place.
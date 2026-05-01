# Ideal TUI Design

This document is the canonical reference for the Terminal OS TUI design. All screen implementations must match these mockups and follow these design decisions.

---

## Design Philosophy

**Three rules:**

1.  Every pixel answers one of the four AI questions (WHO / WHAT / NOW / WHY)
2.  The terminal is not a limitation — it's the aesthetic. Dense, information-rich, zero chrome waste
3.  Context switches are intentional — full-width screens, not split panes fighting for space (except Chat, where the channel list is essential for navigation)

---

## Global Chrome

Every screen shares the same top + bottom chrome:

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops              ◆ Terminal OS             │  ← top bar (1 line)
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│                    [screen content]                              │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│ space:menu  ctrl+k:search  tab:panel  j/k:move  i:edit  q:quit │  ← status bar (1 line)
└─────────────────────────────────────────────────────────────────┘
```

- **Top bar**: mode pill (NORMAL / INSERT / LEADER / AI ACTIVE) + workspace name + app name
- **Status bar**: context-aware keybindings (change per screen + mode)
- **Terminal height - 2** goes to screen content

---

## Screen 1: Situation (`<leader>h`)

_Answers: WHO is online + doing what, WHAT needs attention NOW, recent activity_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├──────────────────┬──────────────────────────────────────────────┤
│  THE TEAM        │  SINCE YOU WERE LAST HERE                    │
│                  │                                              │
│  ● alice         │  10:42  @alice  logged decision:             │
│    Focus: TUI    │         "Use Go for TUI"                     │
│                  │                                              │
│  ● bob           │  10:30  @bob   completed task:              │
│    Focus: API    │         "Setup Redis"              [→ peek]  │
│                  │                                              │
│  ○ charlie       │  09:15  @dave  created task:                │
│                  │         "Update API Docs"          [→ peek]  │
│  ● dave          │                                              │
│                  │  09:00  @alice  sent message in #backend    │
│                  │         "WebSocket retry logic is done"      │
│                  │                                              │
├──────────────────┴──────────────────────────────────────────────┤
│  ⚑ NEEDS ATTENTION                                              │
│  [!] Overdue · Fix WebSocket Retry                              │
│  [!] Blocked · Database Migration (waiting on @charlie)         │
├─────────────────────────────────────────────────────────────────┤
│  ◎ TEAM FOCUS TODAY                                             │
│  Shipping the first functional prototype of the Go-based TUI.   │
└─────────────────────────────────────────────────────────────────┘
│ tab:panel  j/k:scroll  →:peek  ctrl+a:AI  q:quit               │
```

**Panels:**

- Two focusable panels (Tab to cycle): THE TEAM (left) and SINCE YOU WERE LAST HERE (right, scrollable activity feed)
- NEEDS ATTENTION: fixed bottom section, always visible, no focus
- TEAM FOCUS TODAY: fixed bottom section, always visible, no focus

---

## Screen 2: Chat (`<leader>c`)

_Exception: Chat gets a narrow sidebar. Channel list is the core navigation unit._

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├─────────────┬───────────────────────────────────────────────────┤
│  CHANNELS   │  #backend                                        │
│             │                                                   │
│  #general   │  10:42  alice   Hey, just pushed the WS retry    │
│  #backend ◄ │         fix. Can someone review?                  │
│  #infra     │                                                   │
│  #releases  │  10:44  bob     On it. Give me 10 min            │
│             │                                                   │
│  DIRECT     │  10:51  alice   Also logged a decision on this — │
│             │         <leader>d to see "WS Retry Strategy"      │
│  ● alice    │                                                   │
│  ● bob      │  10:55  bob     LGTM. Merging.                   │
│  ○ charlie  │                                                   │
│             │  ─────────────────────────────────────── now ─── │
│             │                                                   │
│             │  ┌─ reply ────────────────────────────────────┐  │
│             │  │ >                                           │  │
│             │  └────────────────────────────────────────────┘  │
└─────────────┴───────────────────────────────────────────────────┘
│ tab:panel  j/k:scroll  i:reply  →:peek thread  ctrl+a:AI       │
```

**Panels:**

- Channel sidebar: ~16 cols, fixed
- Message pane: remaining width, scrollable
- `→` on a message opens Thread Peek overlay
- `i` focuses the reply box (INSERT mode)

---

## Screen 3: Tasks (`<leader>t`)

_Answers: NOW — what's the work, who owns it, what's blocked_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├──────────────────────────────┬──────────────────────────────────┤
│  TASKS                 [n]ew │  TASK DETAIL                    │
│                              │                                  │
│  ▼ In Progress               │  Fix WebSocket Retry            │
│  ► Fix WebSocket Retry  ●    │  ─────────────────────────────  │
│    @alice · overdue          │  Status    In Progress (overdue) │
│                              │  Owner     @alice                │
│  ► Setup Redis          ✓    │  Created   2026-02-25            │
│    @bob · done               │  Due       2026-02-27            │
│                              │                                  │
│  ▼ Blocked                   │  Description                    │
│  ► Database Migration   ⚑    │  Implement exponential backoff  │
│    @charlie · waiting        │  for WS reconnect logic         │
│                              │                                  │
│  ▼ Todo                      │  Linked Decision                │
│  ► Update API Docs           │  → "WS Retry Strategy" (02-25)  │
│    @dave                     │                                  │
│  ► Write E2E tests           │  Source Thread                  │
│    unassigned                │  → #backend · 10:51 today       │
│                              │                                  │
└──────────────────────────────┴──────────────────────────────────┘
│ tab:panels  j/k:select  →:peek thread  n:new  e:edit  ctrl+a:AI│
```

**Panels:**

- Left: task list grouped by status (In Progress / Blocked / Todo / Done)
- Right: detail view of selected task, with links to decisions and source threads
- `→` opens Thread Peek
- `n` enters INSERT to create a new task

---

## Screen 4: Decisions (`<leader>d`)

_Answers: WHY — the reasoning behind the work_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├──────────────────────────────┬──────────────────────────────────┤
│  DECISIONS             [n]ew │  DECISION DETAIL                │
│                              │                                  │
│  02-27  Use Go for TUI  ◄    │  Use Go for TUI                 │
│         @alice               │  ─────────────────────────────  │
│                              │  Logged by  @alice              │
│  02-25  WS Retry Strategy    │  Date       2026-02-27          │
│         @alice               │  Status     Active              │
│                              │                                  │
│  02-20  SQLite for Dev        │  Context                        │
│         @bob                 │  Python/Textual was too slow    │
│                              │  for the animation requirements. │
│  02-15  JWT Auth              │  Go+Bubbletea gives us native   │
│         @bob                 │  terminal performance.           │
│                              │                                  │
│                              │  Alternatives Considered        │
│                              │  • Stay with Python/Textual     │
│                              │  • Rust/Ratatui (too complex)   │
│                              │                                  │
│                              │  Source Thread                  │
│                              │  → #backend · 02-25 · 14:32    │
│                              │                                  │
└──────────────────────────────┴──────────────────────────────────┘
│ tab:panels  j/k:select  →:peek thread  n:new  e:edit  ctrl+a:AI│
```

**Panels:**

- Left: decision list (date · title · author)
- Right: full decision detail — context, alternatives considered, source thread link
- Same two-panel pattern as Tasks

---

## Screen 5: Focus (`<leader>f`)

_Answers: WHO is working on WHAT today — personal daily log_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├─────────────────────────────────────────────────────────────────┤
│  DAILY FOCUS · Friday, Feb 28                                   │
│  ─────────────────────────────────────────────────────────────  │
│                                                                  │
│  Your Focus Today                                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Working on TUI screens: Situation + Chat layout          │   │
│  └─────────────────────────────────────────────────────────┘   │
│  [i to edit]                                                    │
│                                                                  │
│  Today's Tasks                            [linked from Tasks]   │
│  ● Fix WebSocket Retry  (overdue)         → see Tasks screen   │
│  ○ Write E2E tests                                              │
│                                                                  │
│  ─────────────────────────────────────────────────────────────  │
│  THE TEAM TODAY                                                 │
│                                                                  │
│  ● alice     Working on TUI screens: Situation + Chat           │
│  ● bob       Reviewing PR #42, then Redis config                │
│  ● dave      Updating API docs per new schema                   │
│  ○ charlie   (no focus set)                                     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
│ i:set focus  j/k:scroll  ctrl+a:AI  q:quit                     │
```

**Sections:**

- Top: your own focus text (editable) + linked tasks for the day
- Bottom: whole team's focus entries
- This is the primary data source for the AI layer's WHO question

---

## Screen 6: Docs (`<leader>D`)

_Answers: WHAT — company direction, plans, strategies_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├──────────────────────┬──────────────────────────────────────────┤
│  DOCS          [n]ew │  tui-architecture.md                    │
│                      │  ─────────────────────────────────────  │
│  ▼ Strategy          │  Last edited: @alice · 2026-02-27       │
│    Company Vision    │                                          │
│    Q1 Roadmap    ◄   │  # TUI Architecture                    │
│                      │                                          │
│  ▼ Technical         │  The TUI is built with Go 1.24 +       │
│    tui-architecture  │  Bubbletea following the Elm            │
│    api-design        │  architecture pattern.                  │
│    database-schema   │                                          │
│                      │  ## AppModel                            │
│  ▼ Processes         │                                          │
│    On-call Runbook   │  The central model owns all screens     │
│    Deploy Process    │  and overlays. It handles all input      │
│                      │  routing and delegates view rendering    │
│                      │  to the active screen.                  │
│                      │                                          │
│                      │  ...                                     │
│                      │                                          │
└──────────────────────┴──────────────────────────────────────────┘
│ tab:panels  j/k:select  i:edit  n:new  ctrl+a:AI  q:quit       │
```

**Panels:**

- Left: folder tree of git-backed markdown files
- Right: rendered markdown preview of selected doc
- `i` opens edit mode (inline editor or drops to `$EDITOR`)
- `n` creates a new doc

---

## Screen 7: Workspace Context (`<leader>w`)

_The ground truth correction layer for the AI — explicit, editable facts_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├─────────────────────────────────────────────────────────────────┤
│  WORKSPACE CONTEXT                               [i:edit field] │
│  The AI reads this directly. Keep it accurate.                  │
│  ─────────────────────────────────────────────────────────────  │
│                                                                  │
│  COMPANY                                                        │
│  Name        Terminal OS (by Cirql Labs)                        │
│  Mission     Terminal-native workspace + AI context engine      │
│              for small technical teams                          │
│  Stage       Early product, pre-launch                          │
│                                                                  │
│  TEAM                                                           │
│  Size        4 (alice, bob, charlie, dave)                      │
│  Stack       Python/FastAPI · Go/Bubbletea · Redis · SQLite     │
│  Timezone    Mostly UTC-5                                        │
│                                                                  │
│  CURRENT FOCUS                                                  │
│  Sprint Goal Ship functional TUI prototype (end of Feb)         │
│  Blockers    Charlie unavailable this week                      │
│  NOT doing   Mobile app, OAuth, multi-tenant                    │
│                                                                  │
│  CORRECTION / NUDGE                                             │
│  ⚠ "The AI keeps suggesting we add a mobile app. We won't."    │
│  ⚠ "Redis is for events only, not primary storage."            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
│ j/k:move field  i:edit  a:AI suggest  ctrl+a:AI chat  q:quit   │
```

**Interaction:**

- Cursor highlights one field at a time
- `i` edits the highlighted field inline
- `a` asks AI to suggest a value based on observed activity
- Corrections/nudges are free-text entries that bias the AI layer's responses

---

## Screen 8: People (`<leader>p`)

_Answers: WHO — deep profiles, history, skills, current state_

```
┌─────────────────────────────────────────────────────────────────┐
│ NORMAL  #engineering-ops                        ◆ Terminal OS   │
├──────────────────────┬──────────────────────────────────────────┤
│  PEOPLE              │  alice                                   │
│                      │  ─────────────────────────────────────  │
│  ● alice         ◄   │  Role        Lead Engineer              │
│  ● bob               │  Status      ● Online                   │
│  ○ charlie           │  Focus today Working on TUI screens     │
│  ● dave              │                                          │
│                      │  Skills      Go · Python · Systems      │
│                      │                                          │
│                      │  Recent Activity                        │
│                      │  02-27  logged decision: "Use Go TUI"   │
│                      │  02-27  completed: "Setup Lipgloss"     │
│                      │  02-25  created: "WS Retry" task        │
│                      │                                          │
│                      │  Owns                                   │
│                      │  ● Fix WebSocket Retry  (overdue)       │
│                      │  ○ Write E2E tests                      │
│                      │                                          │
│                      │  Notes (editable)                       │
│                      │  Primary TUI developer. Prefers         │
│                      │  async review over sync meetings.       │
└──────────────────────┴──────────────────────────────────────────┘
│ j/k:select  i:edit notes  ctrl+a:AI  q:quit                    │
```

**Panels:**

- Left: member list with online status dots
- Right: full profile — role, focus, skills, recent activity, owned tasks, free-text notes

---

## Overlays

### Command Palette (`Ctrl+K`)

Centered modal, floating over any screen.

```
┌───────────────────────────────────────┐
│  > _                                  │
├───────────────────────────────────────┤
│  ⎋ Situation                          │
│  💬 Chat                              │
│  ✓ Tasks                              │
│  ◎ Decisions                          │
│  ◆ Focus                             │
│  📄 Docs                             │
│  ⚙ Workspace Context                 │
│  👤 People                            │
│ ─────────────────────────────────     │
│  New Task                             │
│  New Decision                         │
│  Set Focus                            │
└───────────────────────────────────────┘
```

Fuzzy-filtered as you type. `j/k` to navigate, `Enter` to select, `Esc` to dismiss.

---

### AI Pane (`Ctrl+A`)

Centered modal, wider. Context-aware — knows which screen and item is active.

```
┌───────────────────────────────────────────────┐
│  AI GHOST                    [esc to dismiss]  │
│  Context: Task · Fix WebSocket Retry           │
├───────────────────────────────────────────────┤
│                                                │
│  Based on the task and linked thread, here     │
│  are the blockers I see:                       │
│                                                │
│  1. No assigned reviewer yet                   │
│  2. Retry config not in workspace context      │
│                                                │
│  Suggested actions:                            │
│  [A] Create task: "Assign reviewer for #42"    │
│  [B] Update workspace context: Retry config    │
│                                                │
├───────────────────────────────────────────────┤
│  > _                                           │
│  ─────────────────────────────────────────     │
│  a/b: confirm action  enter: send  esc: close  │
└───────────────────────────────────────────────┘
```

AI can propose actions (create task, log decision, update context). Actions always require explicit confirmation — never silent writes.

---

### Thread Peek (`→` on any linked item)

Right-side drawer, slides in over the current screen.

```
                              ┌───────────────────────┐
                              │  THREAD PEEK    [←esc] │
                              │  #backend · 10:51      │
                              ├───────────────────────┤
                              │  alice                 │
                              │  WS retry PR is up.    │
                              │  Exponential backoff   │
                              │  with jitter.          │
                              │                        │
                              │  bob                   │
                              │  Looks good. One nit:  │
                              │  max retry cap?        │
                              │                        │
                              │  alice                 │
                              │  10 retries, then      │
                              │  hard fail + notify.   │
                              └───────────────────────┘
```

`←` or `Esc` to close. Scroll with `j/k`. Read-only.

---

## Key Design Decisions

| Decision | Why |
| --- | --- |
| Full-width screens (except Chat) | Every screen owns its full context — no wasted columns, no split-pane context confusion |
| Chat keeps a narrow sidebar | Channel identity IS navigation in chat; hiding it loses discoverability |
| Two-panel pattern for Tasks + Decisions | List → Detail is the natural mental model; avoids modal drilling |
| Activity feed as right panel on Situation | "What changed since you were last here" is the most valuable info on login |
| NEEDS ATTENTION always pinned | Blocked/overdue items should never scroll below the fold |
| Workspace Context as its own screen | Explicit ground truth beats inferred context — teams should own what the AI believes |
| `→` to peek threads everywhere | Threads are the source of truth for any artifact; fast access without full context switch |
| Leader key only in NORMAL mode | Prevents accidental screen jumps while typing in INSERT mode |
| AI actions always require confirmation | Never silent writes — trust is built by showing intent before acting |

---

## Navigation Reference

| Key | Action |
| --- | --- |
| `<leader>h` | Situation screen |
| `<leader>c` | Chat screen |
| `<leader>t` | Tasks screen |
| `<leader>d` | Decisions screen |
| `<leader>f` | Focus screen |
| `<leader>D` | Docs screen |
| `<leader>w` | Workspace Context screen |
| `<leader>p` | People screen |
| `<leader>a` | Toggle AI Pane |
| `Ctrl+K` | Command Palette |
| `Ctrl+A` | Toggle AI Pane |
| `Tab` | Next panel (within screen) |
| `Shift+Tab` | Previous panel |
| `j / ↓` | Move down |
| `k / ↑` | Move up |
| `→` | Open Thread Peek |
| `← / Esc` | Close overlay / return to Situation |
| `i` | Enter INSERT mode |
| `Esc` | Return to NORMAL mode |
| `n` | New item (context-dependent) |
| `e` | Edit selected item |
| `q` | Quit |

Leader key default: `Space`. Configurable in `config.toml` under `[keys] leader`.
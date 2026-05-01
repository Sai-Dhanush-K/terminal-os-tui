# Screen: Tasks

**Type: Screen** — full terminal.

## Purpose

A complete view of all work in the workspace. Fast, keyboard-driven. The design prioritises signal over completeness: you should understand what matters in 10 seconds. Task creation, editing, and detail all happen as overlays — you never leave the list to do something with a task.

---

## Layout

```
← home  /  tasks                                          [n] new task
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  view: mine    [1] mine  [2] all  [3] by person  [4] by status


  BLOCKED                                                          1
  ──────────────────────────────────────────────────────────────────
  ✖  set up staging environment              @bob    4d no update ←


  HIGH PRIORITY                                                    2
  ──────────────────────────────────────────────────────────────────
  ▶  fix login timeout bug                   @alice  in progress
     ↳ #eng · "just pushed the auth fix"

  ○  write API documentation                 @you    todo · due fri


  MEDIUM                                                           3
  ──────────────────────────────────────────────────────────────────
  ○  onboarding doc first draft              —       todo
  ○  set up error monitoring                 @bob    todo
  ▶  implement rate limiting                 @carol  in progress


  DONE THIS WEEK                                                   4
  ──────────────────────────────────────────────────────────────────
  ✓  API endpoint refactor                   @bob    shipped yesterday
  ✓  auth token refresh flow                 @alice  shipped tue


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Elements

### View Switcher

```
  view: mine    [1] mine  [2] all  [3] by person  [4] by status
```

| View | Shows |
| --- | --- |
| `mine` | tasks assigned to you |
| `all` | every open task |
| `by person` | grouped by assignee |
| `by status` | blocked → in progress → todo → done |

---

### Task Status Icons

| Icon | Meaning |
| --- | --- |
| `✖` red | blocked |
| `▶` | in progress |
| `○` | todo |
| `✓` dim | done |

---

### Task Row

```
  ▶  fix login timeout bug                   @alice  in progress
     ↳ #eng · "just pushed the auth fix"
```

Line 1: icon · title · assignee · status/metadata.  
Line 2 (optional): linked thread. `→` on this line opens **Thread Peek overlay**.

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | navigate tasks | —   |
| `Enter` | open task detail | overlay |
| `n` | new task | overlay |
| `s` | cycle status of selected task | — (instant) |
| `a` | reassign selected task | overlay |
| `x` | mark selected task done | — (instant) |
| `D` | log selected task as a decision | overlay |
| `→` on linked thread | peek at thread | overlay |
| `1` / `2` / `3` / `4` | switch view | —   |
| `/` | search tasks | overlay |
| `Esc` | go home | screen |
| `Ctrl+K` | command palette | overlay |
| `<leader>a` | AI pane | overlay |

---

## Overlays That Appear On This Screen

### Task Detail Overlay

`Enter` on any task. Opens inline — pushes content down, the task row stays visible as the header.

```
  ▶  fix login timeout bug                   @alice  in progress
  ┌──────────────────────────────────────────────────────────────────
  │
  │  fix login timeout bug
  │  ──────────────────────────────────────────────────────────────
  │  status      in progress          priority    high
  │  assignee    @alice               created     feb 18 · by you
  │  due         —                    updated     today 10:42am
  │
  │  description
  │  Users are getting logged out after 30 min even with "remember
  │  me" checked. Likely token refresh issue.
  │
  │  linked thread
  │  #eng · alice, feb 18 · "users reporting random logouts"
  │                                                  [→] peek thread
  │
  │  history
  │  today      alice → in progress
  │  feb 18     created · assigned alice · set high priority
  │
  │  [e] edit  [a] reassign  [s] status  [D] log decision  [x] done
  │
  └──────────────────────────────────────────────────────────────────
```

`[→] peek thread` → opens **Thread Peek overlay** on top of the detail.  
`[e] edit` → opens **Task Edit overlay** on top of the detail.  
`Esc` → closes detail, back to task list.

---

### Task Creation Overlay

`n` from the task list. Floats over the bottom of the screen.

```
┌─ new task ──────────────────────────────────────────────────────────┐
│                                                                      │
│  title     > _                                                       │
│  assign to > you         Tab to cycle: you · alice · bob · carol    │
│  priority  > medium      Tab to cycle: low · medium · high · critical│
│  due date  > _           optional · format: fri / feb 28            │
│                                                                      │
│  natural language: "fix password reset, assign alice, high, due fri" │
│                                                                      │
│  [Enter] create · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

Natural language parsing: type a full description in the title field, app parses assignee, priority, and due date out of it. Confirmation shown before creating.

---

### Task Edit Overlay

`e` on a selected task or within task detail. Same form as creation, pre-filled.

```
┌─ edit task ─────────────────────────────────────────────────────────┐
│                                                                      │
│  title     > fix login timeout bug_                                  │
│  assign to > alice                                                   │
│  priority  > high                                                    │
│  due date  > _                                                       │
│                                                                      │
│  [Enter] save · [Tab] next field · [Esc] cancel                     │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Reassign Overlay

`a` on a selected task. Minimal — just the assignee field.

```
┌─ reassign task ─────────────────────────────────────────────────────┐
│  fix login timeout bug                                               │
│                                                                      │
│  assign to > alice_       Tab to cycle through team members          │
│                                                                      │
│  [Enter] reassign · [Esc] cancel                                     │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Thread Peek Overlay

`→` on a linked thread reference in a task row or task detail. Opens on the right side of the screen, full height, ~45% width.

```
                      ┌─ #eng thread ─────────────────────────────────┐
                      │  alice   Feb 18  10:14am                      │
                      │  users are reporting random logouts after      │
                      │  about 30 minutes. anyone else seeing this?    │
                      │                                                │
                      │  bob   Feb 18  10:22am                        │
                      │  yes. looks like the token isn't refreshing    │
                      │                                                │
                      │  alice   Feb 18  10:25am                      │
                      │  ok i'll dig into the token refresh logic      │
                      │                                                │
                      │  [Enter] open full channel · [Esc] close       │
                      └────────────────────────────────────────────────┘
```

`Enter` → navigates to full **Channel screen** at this thread position.  
`Esc` → closes peek, back to wherever you were.

---

### Inline Search Overlay

`/` from the task list. Filters list in real time as you type.

```
  / redis_

  ──────────────────────────────────────────────────────────────────
  ○  set up Redis for caching               @carol   todo
  ✓  Redis connection pooling               @bob     done · feb 15
```

`Esc` clears search and restores full list.

---

## States

### No open tasks

```
  ✓  no open tasks

     [n] create a new task
```

### Filtered view empty

```
  nothing assigned to you right now

  [2] see all tasks · [n] create one
```
# Screen: Daily Focus

**Type: Screen** — full terminal.

## Purpose

Async standup built into the workflow. Three questions, once a day, per person. Submission and detail happen as overlays — you see the full team picture at all times.

---

## Layout (after everyone submitted)

```
← home  /  focus                                              Mon Feb 20
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  3 / 3 submitted today                                  [h] history


  alice  ✓  9:03am
  ─────────────────────────────────────────────────────────────────
  shipped    auth fix PR, reviewed bob's API changes
  today      finish Redis caching implementation, write tests
  blockers   —


  bob  ✓  9:17am
  ─────────────────────────────────────────────────────────────────
  shipped    API endpoint refactor (all 12 endpoints)
  today      review alice's PR, write integration tests
  blockers   need AWS creds for staging — @you can you help?


  you  ✓  9:31am
  ─────────────────────────────────────────────────────────────────
  shipped    DB schema finalised, migrations written
  today      start Go backend skeleton, connect to Postgres
  blockers   —


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Layout (before you've submitted)

Your slot shows at the bottom with a gentle inline prompt:

```
  you  ○  not submitted yet
  ─────────────────────────────────────────────────────────────────
  [n] submit your focus for today — takes about 60 seconds
```

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `n` or `f` | submit your focus (if not done) | overlay |
| `e` | edit your entry (if submitted, before midnight) | overlay |
| `Enter` on any entry | view full detail | overlay |
| `h` | open history view | screen |
| `Esc` | go home | screen |
| `Ctrl+K` | command palette | overlay |
| `<leader>a` | AI pane | overlay |

---

## Overlays That Appear On This Screen

### Focus Submission Overlay

`n` or `f` when you haven't submitted. Floats over the bottom third. Other entries remain visible and readable above.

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

On submit: overlay closes. Your entry appears with `✓` and submission time. Situation screen updates.

---

### Focus Edit Overlay

`e` on your submitted entry (editable until midnight). Same form, pre-filled.

---

### Focus Detail Overlay

`Enter` on any team member's entry. Expands inline below the entry.

```
  alice  ✓  9:03am
  ┌──────────────────────────────────────────────────────────────────
  │
  │  shipped
  │  Auth fix PR merged — fixed the 30-min timeout issue.
  │  Also reviewed bob's API endpoint refactor.
  │
  │  today
  │  Finishing the Redis caching implementation. Will write
  │  tests once the implementation is solid.
  │
  │  blockers
  │  None today.
  │
  │  [m] message alice · [T] create task from this · [Esc] close
  │
  └──────────────────────────────────────────────────────────────────
```

`[m]` → opens DM overlay.  
`[T]` → opens **Task Creation overlay** with alice's "today" pre-filled as the task title.  
`Esc` → close detail.

---

## Screen: Focus History

**Type: Screen** — navigated to with `h` from the Focus screen.

```
← focus  /  history
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  showing: all    [1] all  [2] just you  [3] alice  [4] bob

  ◂ prev week    Feb 13 – Feb 19    next week ▸
  ──────────────────────────────────────────────────────────────────

  Fri Feb 19
  alice   shipped: auth fix PR · today: finish & merge · blockers: —
  bob     shipped: API refactor · today: tests · blockers: AWS creds
  you     shipped: schema · today: migrations · blockers: —

  Thu Feb 18
  alice   shipped: — · today: start auth fix · blockers: —
  bob     shipped: 6 endpoints · today: finish refactor · blockers: —
  you     shipped: data model doc · today: schema · blockers: —

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

`←` / `→` — move between weeks.  
`Enter` on a row — opens **Focus Detail overlay** for that entry.  
`Esc` — back to Focus screen.

---

---

# Overlay: AI Pane

**Type: Overlay** — slides up from the bottom of whatever screen you're on. Toggle with `<leader>a` from anywhere.

## Layout

```
[current screen content — dimmed, shrunk to ~60% height]

┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
  AI                                                         [Esc] close
  ────────────────────────────────────────────────────────────────────

  ▸ what did we decide about the database?

  We've made two decisions about the database:

  1. Postgres as primary (Feb 12) — chosen for pgvector support
     and team familiarity.

  2. Redis for session caching (Feb 20, today) — chosen over
     in-memory because sessions are lost on every deploy.

  ↳ source: decision "Postgres as primary database"          [→]
  ↳ source: decision "Use Redis for session caching"         [→]
  ↳ source: #eng · alice · Feb 20 11:02am                   [→]

  > _
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
```

---

## Behaviour

- Opens from any screen without losing your place
- Context-aware: if you're in #eng, "summarise this week" means #eng
- Streams responses token by token — no spinner, text appears live
- Sources are cited and jumpable: `Enter` on a `[→]` source opens a **Thread Peek overlay** or **Decision Detail overlay** on top of the AI pane
- Multi-turn: follow-up questions use context from the previous exchange
- Session-scoped: query history does not persist between sessions
- **Can take actions** — see below

---

## Actions

The AI pane is not read-only. It can propose workspace mutations via natural  
language. Every proposed action surfaces a confirmation form before executing.  
The AI never acts silently.

**Supported actions in V1:**

```
> create a task for alice to set up staging env, high priority

  ┌─ create task ──────────────────────────────────────────────────┐
  │  title      set up staging environment                         │
  │  assign to  alice                                              │
  │  priority   high                                               │
  │                                                                │
  │  [Enter] confirm · [Esc] cancel                                │
  └────────────────────────────────────────────────────────────────┘

> log that we decided to use JWT for auth — stateless, no db lookups

  ┌─ log decision ─────────────────────────────────────────────────┐
  │  title      Use JWT for authentication                         │
  │  rationale  stateless — no database lookups on every request   │
  │  tags       #architecture                                      │
  │                                                                │
  │  [Enter] confirm · [Esc] cancel                                │
  └────────────────────────────────────────────────────────────────┘

> mark the Redis setup task as done
> reassign the API docs task to bob
> update our current goal in workspace context
```

The confirmation form is always editable before confirming. You can correct  
the AI's interpretation before it creates anything.

---

## Inline AI Helpers

Separate from the AI Pane. Contextual AI assist triggered **inside each screen**  
with `<leader>i`. The AI knows exactly what you're looking at and acts on it.

```
  [on the Tasks screen, cursor on a task with no description]

  <leader>i

  ┌─ AI assist · fix login timeout bug ────────────────────────────┐
  │  draft description:                                            │
  │                                                                │
  │  Users are being logged out after 30 minutes despite "remember │
  │  me" being checked. Likely a token refresh issue — the refresh │
  │  window may be shorter than the session TTL.                   │
  │                                                                │
  │  [Enter] use this · [e] edit · [Esc] cancel                    │
  └────────────────────────────────────────────────────────────────┘
```

| Screen | Helper behaviour |
| --- | --- |
| Tasks | Draft description · suggest assignee · break into subtasks |
| Decisions | Fill rationale from linked thread · find similar past decisions |
| Chat | Summarise thread · extract action items · detect unlogged decisions |
| Focus | Draft today's update from recent task activity |
| Docs | Generate doc from recent decisions · flag outdated sections |
| Workspace Context | Suggest updates based on recent team activity |

Inline helpers are always opt-in, always Esc-dismissable, and never apply  
changes without an explicit confirmation.

---

## Keybindings

| Key | Action |
| --- | --- |
| `<leader>a` | toggle open / close |
| `Enter` | send query or confirm action |
| `↑` (empty input) | scroll through query history |
| `Enter` on `[→]` source | open source in overlay on top |
| `+` / `-` | resize pane height |
| `Esc` | cancel current action or close pane |
| `<leader>i` | inline helper (on any screen, separate from pane) |

## States

### Empty (first open)

```
  ask anything about your workspace — or tell me to do something.

  try:  what did we decide about the database?
        what is alice working on?
        create a task for bob to write the API docs
        summarise #eng this week

  > _
```

### Streaming

Text appears live. `▌` blinks at end of stream. `Esc` cancels gracefully.

### Action confirmation pending

Input dims. Confirmation form appears above it. `Esc` cancels the action  
and returns focus to the input.

### Nothing found

```
  I don't have any context about Kubernetes in this workspace.
  If it was discussed, it hasn't been captured here yet.
```

---

---

# Overlay: Command Palette

**Type: Overlay** — `Ctrl+K` from anywhere, including inside other overlays.

## Layout (default, nothing typed)

```
  ┌─────────────────────────────────────────────────────────────────┐
  │  > _                                                            │
  ├─────────────────────────────────────────────────────────────────┤
  │  recent                                                         │
  │  ─────────────────────────────────────────────────────────────  │
  │  ▸  #eng                                       channel          │
  │  ▸  fix login timeout bug                      task · @alice    │
  │  ▸  Use Redis for session caching              decision         │
  │                                                                 │
  │  go to                                                          │
  │  ─────────────────────────────────────────────────────────────  │
  │  ▸  #general · #eng · #product                channels         │
  │  ▸  tasks · decisions · focus · docs           modules          │
  │                                                                 │
  │  create                                                         │
  │  ─────────────────────────────────────────────────────────────  │
  │  ▸  new task · new decision · new channel · new doc             │
  └─────────────────────────────────────────────────────────────────┘
```

## As You Type

Filters across all content instantly. Results grouped by type.

```
  ┌─────────────────────────────────────────────────────────────────┐
  │  > redis_                                                       │
  ├─────────────────────────────────────────────────────────────────┤
  │  decisions                                                      │
  │  ▸  Use Redis for session caching              Feb 20           │
  │  ▸  Rate limiting implementation               Feb 8            │
  │                                                                 │
  │  tasks                                                          │
  │  ▸  set up Redis for caching                   @carol · todo    │
  │                                                                 │
  │  messages                                                       │
  │  ▸  "agreed on redis"                          #eng · bob       │
  └─────────────────────────────────────────────────────────────────┘
```

## Type Prefixes

| Prefix | Searches |
| --- | --- |
| `#` | channels only |
| `@` | people only |
| `>` | tasks only |
| `?` | decisions only |
| `/` | docs only |
| `:` | commands only |

## Person Card (`@alice`)

```
  ┌─────────────────────────────────────────────────────────────────┐
  │  > @alice_                                                      │
  ├─────────────────────────────────────────────────────────────────┤
  │  alice  ● active                                                │
  │  ─────────────────────────────────────────────────────────────  │
  │  ▸  message alice                          open DM              │
  │  ▸  see alice's tasks                      2 open               │
  │  ▸  see alice's focus                      submitted 9:03am     │
  │                                                                 │
  │  today    finishing Redis implementation                        │
  │  last     #eng · 45m ago                                        │
  └─────────────────────────────────────────────────────────────────┘
```

## Commands (`:`)

| Command | Action |
| --- | --- |
| `:invite <email>` | invite someone |
| `:new-doc <n>` | Create a markdown doc |
| `:new-channel <n>` | create a channel |
| `:rename-channel <n>` | rename current channel |
| `:archive-channel` | archive current channel |
| `:set-focus-time <HH:MM>` | set daily focus prompt time |
| `:delete` | delete selected item |
| `:help` | show all keybindings |
| `:q` | quit |

## Keybindings

| Key | Action |
| --- | --- |
| `Ctrl+K` | open / close |
| `j` / `k` or `↑` / `↓` | navigate results |
| `Enter` | select |
| `Esc` | close |

---

---

# Screen: Docs

**Type: Screen** — full terminal.

## Purpose

Registry of the team's markdown documents. The TUI doesn't implement an editor — it uses your `$EDITOR`. This screen is a browser and linker.

---

## Layout

```
← home  /  docs                                        [n] new doc
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  /  search docs

  ──────────────────────────────────────────────────────────────────
  data-model.md                    you · updated today · 3.2kb
  onboarding.md                    alice · updated feb 18 · 1.8kb
  api-design.md                    bob · updated feb 17 · 4.1kb
  architecture-decisions.md        you · updated feb 12 · 2.4kb
  team-context.md                  you · created feb 10 · 0.9kb


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | navigate | —   |
| `Enter` | open in `$EDITOR` (suspends TUI) | — (editor) |
| `n` | new doc | overlay |
| `/` | search doc titles | overlay |
| `Esc` | go home | screen |

---

## Overlays That Appear On This Screen

### Doc Creation Overlay

`n` or `:new-doc`. Floats over the bottom.

```
┌─ new doc ───────────────────────────────────────────────────────────┐
│                                                                      │
│  filename  > api-rate-limiting_                                      │
│             → docs/api-rate-limiting.md                             │
│                                                                      │
│  [Enter] create and open in editor · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

Creates the file, TUI suspends, `$EDITOR` opens with a `# Title` template. On editor exit: TUI resumes, `doc.created` event fires, AI layer indexes.

---

### Inline Search Overlay

`/` from the docs list. Filters by filename in real time. Future: searches doc content via AI pane.

---

---

# Screen: Person Context

**Type: Screen** — full terminal. Reached from Situation screen or command palette.

## Purpose

A work-focused view of a specific team member. What they're doing, what they own, how to interact with them. Not a profile — a work context view.

## Layout

```
← home  /  @alice                                             ● active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  alice
  ─────────────────────────────────────────────────────────────────
  today      finishing Redis caching implementation, writing tests
  blockers   —
  last seen  #eng · 45 minutes ago


  OPEN TASKS                                                       2
  ─────────────────────────────────────────────────────────────────
  ▶  fix login timeout bug                             in progress
  ○  write API documentation                           todo · due fri


  RECENT DECISIONS                                                 3
  ─────────────────────────────────────────────────────────────────
  ▸  Use Redis for session caching               Feb 20  #architecture
  ▸  Postgres as primary database                Feb 12  #architecture


  RECENT ACTIVITY
  ─────────────────────────────────────────────────────────────────
     message in #eng                             45m ago
     logged: Redis for session caching           2h ago
     focus submitted                             9:03am


  [m] message alice


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | navigate sections | —   |
| `Enter` on a task | task detail | overlay |
| `Enter` on a decision | decision detail | overlay |
| `m` | open DM with this person | screen (channel) |
| `Esc` | go home | screen |

## Note on Person Quick-View vs Person Context Screen

**Person Quick-View** is an overlay — triggered by `Enter` on a name in chat. Compact card, dismissible with `Esc`. Fast, lightweight.

**Person Context** is a full-screen, triggered from the Situation screen or command palette. Full details, all tasks and decisions visible. For when you need the complete picture.

---

---

# Screen: Onboarding

**Type: Screen** — appears only on first launch.

## Step 1: Init

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  terminal os

  workspace name  > Acme Engineering_
  your name       > Arjun_
  your handle     > arjun_

  [Enter] continue

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## Step 2: Seed Context

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  a few questions to give your workspace context from day one.

  what are you building?
  > _

  top 3 priorities this month?
  > 1. _
    2.
    3.

  who's on your team and what do they do?
  > _

  starting channels?
  > general, eng_

  [Enter] create workspace

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Answers create channels and a `team-context.md` doc. AI layer has baseline context from minute one.

## Step 3: Invite

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  workspace created ✓

  > alice@acme.com_
  > bob@acme.com

  [Enter] send invites · [s] skip

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

After this: Situation screen loads. No tour, no tooltips. Just the app.
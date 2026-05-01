# Screen: Decisions Log

**Type: Screen** — full terminal.

## Purpose

Structured institutional memory. Every significant decision the team makes lives here with full context. Creation and detail happen as overlays — you never leave the log to interact with a decision.

---

## Layout

```
← home  /  decisions                          [n] new · [/] search
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  filter: all    [1] all  [2] architecture  [3] product  [4] hiring


  Feb 20
  ──────────────────────────────────────────────────────────────────
  ▸  Use Redis for session caching
     chose redis over in-memory — persistence across deploys
     #architecture · alice, you · from #eng


  Feb 12
  ──────────────────────────────────────────────────────────────────
  ▸  Postgres as primary database
     pgvector support + team familiarity over MySQL
     #architecture · you · from #eng


  Feb 8
  ──────────────────────────────────────────────────────────────────
  ▸  Go for backend, Rust for TUI
     performance + type safety + existing experience
     #stack · you, bob


  Jan 28
  ──────────────────────────────────────────────────────────────────
  ▸  Ship V1 without agents or automation
     earn trust with retrieval first
     #product · all · from #general


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       #eng · tasks · decisions · /
```

---

## Decision Card Format

```
  ▸  Use Redis for session caching
     chose redis over in-memory — persistence across deploys
     #architecture · alice, you · from #eng thread
```

Line 1: `▸` + title — what was decided.  
Line 2: one-line rationale summary.  
Line 3: tags · who made it · source (dim).

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | navigate decisions | —   |
| `Enter` | open decision detail | overlay |
| `n` | new standalone decision | overlay |
| `e` | edit selected decision | overlay |
| `/` | search decisions | overlay |
| `1`–`4` | switch tag filter | —   |
| `Esc` | go home | screen |
| `Ctrl+K` | command palette | overlay |
| `<leader>a` | AI pane | overlay |

---

## Overlays That Appear On This Screen

### Decision Detail Overlay

`Enter` on any decision. Opens inline, pushing content below.

```
  ▸  Use Redis for session caching
  ┌──────────────────────────────────────────────────────────────────
  │
  │  Use Redis for session caching
  │  ──────────────────────────────────────────────────────────────
  │  made       Feb 20 · 11:47am
  │  made by    alice, you
  │  tags       #architecture
  │
  │  summary
  │  Use Redis for session storage rather than in-memory. Decided
  │  in the caching discussion in #eng.
  │
  │  rationale
  │  In-memory session storage is lost on every deploy, logging
  │  out all active users. Redis persists across restarts and
  │  we'll need it for rate limiting anyway later.
  │
  │  alternatives considered
  │  In-memory (rejected: lost on deploy)
  │  Database sessions (rejected: too slow for frequent reads)
  │
  │  source thread
  │  #eng · alice initiated · Feb 20 11:02am
  │  "also we need to decide on the caching approach..."
  │                                            [→] peek thread
  │
  │  [e] edit  [t] link task  [:delete] delete
  │
  └──────────────────────────────────────────────────────────────────
```

`[→] peek thread` → **Thread Peek overlay** on the right.  
`[e] edit` → **Decision Edit overlay** on top.  
`Esc` → close detail, back to decisions list.

---

### Decision Capture Overlay (from chat)

Triggered by `D` on a message in any channel, or from a NEEDS ATTENTION item on the Situation screen. This is the primary creation path — most decisions should be captured from a thread.

```
┌─ log decision · from #eng ──────────────────────────────────────────┐
│                                                                      │
│  ┌── thread context (read-only) ─────────────────────────────────┐  │
│  │  alice 11:02  we need to decide on caching — redis or memory?  │  │
│  │  bob   11:08  agreed on redis. in-memory dies on every deploy   │  │
│  │  you   11:15  ok redis it is, i'll set it up this week          │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  title       > Use Redis for session caching_                        │
│  summary     > chosen over in-memory for persistence across deploys  │
│  rationale   > in-memory lost on deploy · redis needed for rate      │
│                limiting later anyway                                  │
│  alternatives> in-memory (rejected)_                                 │
│  tags        > #architecture_                                        │
│  made by     > alice, you          (auto-filled from thread)         │
│                                                                      │
│  [Enter] log it · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

Title and summary are AI-suggested from thread content. Editable. Made-by is pre-filled from active thread participants.

On submit: overlay closes. In the originating thread, a dim confirmation appears:

```
  ── decision logged ───────────────────────────────────────────────
  ✓  "Use Redis for session caching"        [→] view in decisions
```

---

### Decision Creation Overlay (standalone)

`n` from the decisions screen. No thread context panel.

```
┌─ new decision ──────────────────────────────────────────────────────┐
│                                                                      │
│  title       > _                                                     │
│  summary     > _                                                     │
│  rationale   > _                                                     │
│  alternatives> _           optional                                  │
│  tags        > _           Tab to see your existing tags             │
│  made by     > you         Tab to add others                         │
│  link thread > _           optional · type # to search channels      │
│                                                                      │
│  [Enter] log it · [Tab] next field · [Esc] cancel                   │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Decision Edit Overlay

`e` on a selected decision or from within detail. Same form as creation, pre-filled. A dim `(edited feb 21)` indicator appears on the decision after saving.

---

### Thread Peek Overlay

`[→] peek thread` from within decision detail. Same behaviour as in Tasks screen — opens on the right, `Enter` to go to full channel, `Esc` to close.

---

### Inline Search Overlay

`/` from the decisions screen. Real-time filter across title, summary, rationale, alternatives, and tags.

```
  / redis_

  ──────────────────────────────────────────────────────────────────
  ▸  Use Redis for session caching               Feb 20  #architecture
     chose redis over in-memory — persistence across deploys

  ▸  Rate limiting implementation                Feb 8   #architecture
     redis chosen for rate limiting store
```

`Esc` clears search and restores full list.

---

## States

### No decisions yet

```
  no decisions logged yet

  when you make a significant choice in a thread, press [D] to
  log it here. decisions are your team's institutional memory.

  [n] log your first decision
```

### Search with no results

```
  / kubernetes_

  no decisions mention "kubernetes"

  [n] log a decision about it
```

The `[n]` shortcut pre-fills the search term as the title.

---

## Design Notes

- Decisions are permanent by default. `:delete` requires confirmation and is intentionally buried.
- The source thread link is the most valuable optional field. Capture from threads whenever possible.
- Tags are free-form. After a few decisions, `Tab` in the tags field shows your most-used tags first.
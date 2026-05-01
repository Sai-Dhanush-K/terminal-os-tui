# Screen: Workspace Context

**Type: Screen** — full terminal.

## Purpose

The ground truth layer. The explicit, maintained record of what this team is,  
what they're building, and where they're headed.

Every other data source in the app accumulates organically over time — chat  
builds up, tasks get created, decisions get logged. Workspace Context is  
different: it is intentionally written and kept current. It answers questions  
that wouldn't otherwise be answerable from activity alone: what is this  
company's goal right now? What does each person specialise in? What are the  
key technical choices?

This is what the AI reads as baseline context before enough organic activity  
has accumulated. It is also the correction surface — when the AI misunderstands  
something about the team, you fix it here.

---

## Layout

```
← home  /  context
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  AI reads this as ground truth. Keep it current.          last sync: 2h ago


  COMPANY
  ──────────────────────────────────────────────────────────────────
  about       terminal-native workspace for small engineering teams
  goal        ship V1, sign 3 design partners by end of Q1
  building    replacing Slack + Notion + Linear for dev teams


  TEAM
  ──────────────────────────────────────────────────────────────────
  alice       backend lead — API, auth, data model
  bob         full-stack — TUI, integrations
  carol       PM — roadmap, customer conversations


  STACK
  ──────────────────────────────────────────────────────────────────
  backend     Go · FastAPI · SQLite · Redis
  tui         Go · Bubbletea · Lipgloss
  infra       Docker · self-hosted · no external services in V1


  CURRENT FOCUS
  ──────────────────────────────────────────────────────────────────
  shipping    V1 TUI with full backend integration
  deadline    end of Feb
  blockers    staging environment not set up yet


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
● alice  ● bob  ○ carol                       context · last updated: today
```

---

## Sections

### COMPANY

The one-paragraph version of what this team is doing and why.

| Field | What it captures |
| --- | --- |
| `about` | one-line description of the product/team |
| `goal` | the current measurable goal — what does winning look like this quarter |
| `building` | what the product actually is, in plain terms |

Keep each field to one line. If it needs more than one line, it belongs in Docs.

---

### TEAM

Each person and what they own. Not job titles — ownership.

```
  alice       backend lead — API, auth, data model
```

Format: `name [role] — [what they own]`

This is what the AI uses to answer "who should I ask about X?" or "who owns Y?".  
Update it when responsibilities shift — which they do often in small teams.

---

### STACK

Key technical choices. Not an exhaustive list of every library — the decisions  
that shape the architecture and that an AI should understand when answering  
technical questions.

Detailed rationale for why these choices were made lives in the Decisions Log.  
The Stack section here is the quick reference: "yes we use Redis, yes it's  
self-hosted, no we don't use cloud services in V1."

---

### CURRENT FOCUS

What the team is trying to ship right now. This section has the highest change  
velocity — update it when the sprint changes, when a deadline shifts, when a  
blocker gets resolved.

| Field | What it captures |
| --- | --- |
| `shipping` | what V/feature/milestone is in progress |
| `deadline` | when it needs to be done |
| `blockers` | what's in the way at the team level |

When the AI is asked "what is the team working on right now?", this is the  
primary source it uses.

---

## Keybindings

| Key | Action | Type |
| --- | --- | --- |
| `j` / `k` | navigate fields | —   |
| `e` or `Enter` on a field | edit field inline | overlay |
| `<leader>i` | AI suggests updates based on recent activity | overlay |
| `Esc` | go home | screen |
| `Ctrl+K` | command palette | overlay |

---

## Overlays That Appear On This Screen

### Field Edit Overlay

`e` or `Enter` on any field. Opens the field for inline editing.

```
  CURRENT FOCUS
  ──────────────────────────────────────────────────────────────────
  shipping  ┌─────────────────────────────────────────────────────┐
            │ V1 TUI with full backend integration_               │
            │                               [Enter] save [Esc] cancel│
            └─────────────────────────────────────────────────────┘
  deadline    end of Feb
  blockers    staging environment not set up yet
```

On save: field updates, `last updated: today` refreshes. AI layer is notified  
of the change and updates its context accordingly.

---

### AI Suggest Overlay

`<leader>i` from anywhere on this screen. The AI looks at recent activity  
(focus entries, task completions, new decisions) and suggests what might be  
out of date.

```
┌─ AI suggest · workspace context ────────────────────────────────────┐
│                                                                      │
│  Based on recent activity, these fields may need updating:           │
│                                                                      │
│  blockers → "staging environment not set up yet"                     │
│  bob completed "set up staging env" 2 days ago.                      │
│  Update to: —  ?                                                     │
│                                    [Enter] update · [Esc] skip       │
│                                                                      │
│  goal → "sign 3 design partners by end of Q1"                        │
│  No activity detected toward this goal in 2 weeks.                   │
│  Still current?                                                      │
│                                    [Enter] yes · [e] edit · [Esc] skip│
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

Each suggestion is handled one at a time. `Enter` confirms, `Esc` skips.  
Skipped suggestions don't reappear for 7 days.

---

## The Correction Flow

This screen is the primary interface for correcting the AI's understanding  
of the team. When the AI says something wrong in the AI Pane — wrong stack  
info, outdated team structure, wrong assumption about priorities — the fix  
happens here.

There is no separate "AI settings" or "manage knowledge base" screen. This  
screen IS the knowledge management interface. If it's on this screen, the  
AI knows it. If it's wrong on this screen, that's why the AI got it wrong.

---

## Seeding

This screen is never empty. The onboarding flow (Step 2: Seed Context)  
pre-populates every section from the answers given on first launch:

- "What are you building?" → `about` + `building`
- "Top 3 priorities this month?" → `goal` + `current focus → shipping`
- "Who's on your team and what do they do?" → `team`
- Stack questions → `stack`

From the first session, the AI has a baseline context.

---

## What This Is Not

- **Not a company wiki.** Detailed architecture docs, runbooks, onboarding  
    guides, and product specs live in the Docs screen. This screen is the  
    30-second version.
- **Not a settings page.** There are no toggles, preferences, or  
    configurations here. It is a living document, not a control panel.
- **Not permanent.** Fields are expected to change. A team that hasn't  
    updated its current focus in 3 weeks has stale context. The `last updated` timestamp makes this visible.

---

## States

### Stale fields

Fields that haven't been updated in more than 2 weeks show a dim warning:

```
  CURRENT FOCUS                                     ⚠ last updated: 18d ago
  ──────────────────────────────────────────────────────────────────
  shipping    V1 TUI with full backend integration
```

Not a blocker. Just visible. The team decides what to do.

### New workspace (just onboarded)

All fields are pre-filled from onboarding. The header reads:

```
  filled from onboarding · review and adjust anything that's off
```
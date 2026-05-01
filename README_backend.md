# Terminal OS — TUI Frontend

A fast, keyboard-driven terminal UI for Terminal OS project management. This is the Textual-based frontend that connects to the Terminal OS Django backend.

It combines:

* project management
* team chat
* task tracking
* decision logging
* focus alignment

into one unified terminal-native workspace.

---

# Why Terminal OS?

Modern teams switch between too many fragmented tools:

* Slack
* Jira
* Notion
* Docs
* Email

Terminal OS brings these workflows together into a fast, keyboard-driven interface built for high-focus teams.

---

# MVP Features

### Situation Screen

See:

* what changed since last login
* tasks needing attention
* blockers you can resolve
* important pending decisions

---

### Real-Time Team Chat

* channels
* DMs
* task tagging
* threaded replies

---

### Task Management

Jira-lite task workflow:

* create/update tasks
* assign owners
* blockers
* subtasks
* comments

---

### Decisions System

Structured markdown decision records:

* decision title
* markdown content
* mentions

---

### Team Focus Tracking

Daily:

* individual focus
* team focus

---

### Workspace Context

Shared team understanding:

* mission
* sprint goals
* blockers
* priorities

---

# Tech Stack

Backend:

* Django
* Django REST Framework
* Django Channels

Frontend:

* Textual TUI

Database:

* SQLite (MVP)

Realtime:

* WebSockets

---

# Architecture Philosophy

Terminal OS uses:

### Backend = Source of Truth

All canonical data lives in backend.

### REST for CRUD

Used for:

* create
* read
* update
* delete

### WebSockets for Real-Time

Used for:

* chat messages
* live task updates
* instant team sync

---

# Open Source Goals

Terminal OS is being built as:

* a real product MVP
* an experimentation platform
* an AI-ready collaboration layer for future intelligent workflows

---

# Future Roadmap

* AI context-aware assistant
* smart task suggestions
* semantic decision search
* Git-backed decision versioning
* multi-workspace support

---

# Development Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

# Contributing

Contributions are welcome.

Please read:

```bash
instructions.md
```

before submitting PRs.

---

# Project Status

Current stage:

### MVP under active development

---

# Vision

Terminal OS aims to become:

> “The operating system for modern teams inside the terminal.”

---

MIT License

# Navigation Model & Screen Types

## The Leader Key

Throughout this document, `<leader>` refers to a configurable prefix key.  
The default is **Space**. It is set in `config.toml` under `[keys] leader`.

`<leader>c` means: press Space, then press c. This follows vim conventions.  
In INSERT mode, the leader key behaves as a normal character — it only acts  
as a prefix in NORMAL mode.

---

## The Core Distinction

Every interaction in Terminal OS is either a **screen** or an **overlay**.

**Screens** are intentional context switches. You're going somewhere to spend time. The full terminal becomes that thing. Previous content is gone until you navigate back.

**Overlays** are quick actions that float on top of where you already are. You do something, dismiss it, and you're back exactly where you were — same scroll position, same selected item, nothing lost.

The rule: **if the interaction takes less than 60 seconds, it's an overlay. If you're going somewhere to stay, it's a screen.**

---

## All Screens (full terminal replacement)

| Screen | How to reach |
| --- | --- |
| Situation (home) | `Esc` from anywhere · `<leader>h` |
| Chat / Channel | `<leader>c` · command palette · select channel |
| Tasks | `<leader>t` · command palette |
| Decisions Log | `<leader>d` · command palette |
| Daily Focus | `<leader>f` · command palette |
| Docs | `<leader>D` · command palette |
| Workspace Context | `<leader>w` · command palette |
| People | `<leader>p` · command palette · `Enter` on a person |
| History (focus) | `h` from within the Focus screen |

Screens exist on a stack. `Esc` pops you back. `<leader>h` jumps directly home.

---

## All Overlays (float on top of current screen)

| Overlay | Trigger | Dismissed by |
| --- | --- | --- |
| Command Palette | `Ctrl+K` from anywhere | `Esc` · selecting an item |
| AI Pane | `<leader>a` from anywhere | `Esc` · `<leader>a` again |
| Task Creation | `n` on Tasks screen · `T` on a message | `Esc` · `Enter` to submit |
| Task Detail | `Enter` on a task | `Esc` |
| Decision Capture | `D` on a message/thread | `Esc` · `Enter` to submit |
| Decision Creation | `n` on Decisions screen | `Esc` · `Enter` to submit |
| Decision Detail | `Enter` on a decision | `Esc` |
| Focus Submission | `n` or `f` when not submitted | `Esc` · `Enter` to submit |
| Focus Edit | `e` on your submitted entry | `Esc` · `Enter` to save |
| Focus Detail | `Enter` on someone's entry | `Esc` |
| Thread Peek | `→` on a linked thread reference | `Esc` |
| Person Quick-View | `Enter` on a name/handle in chat | `Esc` |
| Doc Creation | `:new-doc` · `n` on Docs screen | `Esc` · `Enter` to create |
| Notification Flag | automatic — app surfaces it | `Esc` · auto-dismisses after 8s |
| Inline Search | `/` — context-sensitive | `Esc` |

---

## Overlay Rules (apply to all overlays)

1.  `Esc` **always dismisses** — no exceptions, no "are you sure." If you've typed something and press Esc, it's gone. Undo is `u` after dismissal if you submitted accidentally.
2.  **Content behind dims but stays visible** — you never fully lose sight of where you came from.
3.  **Overlays never stack more than two deep** — opening an overlay from within an overlay closes the first one. Command palette is the only exception: it can open from anywhere including inside another overlay.
4.  **Input focus is immediate** — overlays that require typing grab keyboard focus the moment they open. No need to click or press anything extra.
5.  **Position is consistent** — creation forms always appear at the bottom. Detail views always appear inline (pushing content down). Peek views always appear on the right side. Notifications always appear top-right.
6.  **Scroll position is preserved** — when you dismiss an overlay, you return to exactly where you were in the underlying screen. Same scroll position, same selected item.

---

## The Three-Layer Model (revised)

```
Layer 1: Situation (home)                    ← always a screen
    ↕ Esc / Enter
Layer 2: Module screens                      ← always screens
    ↕ overlays float on top of layer 2
Layer 2.5: Overlays                          ← float on any screen
    (task detail, decision capture,
     thread peek, person quick-view, etc.)
```

The old strict three-layer model was too rigid. Overlays live between layers — they don't replace screens, they augment them.

---

## Navigation Keybindings (universal)

These work on every screen without exception:

| Key | Action |
| --- | --- |
| `Esc` | dismiss overlay · go back one screen · (at home: nothing) |
| `<leader>h` | jump directly to Situation home from anywhere |
| `Ctrl+K` | open command palette (works even inside overlays) |
| `j` / `k` | navigate up / down |
| `Enter` | go deeper / confirm / select |
| `<leader>a` | toggle AI pane |
| `/` | open inline search (context-sensitive) |
| `:` | open command mode |

## Module Jump Bindings

| Key | Destination |
| --- | --- |
| `<leader>h` | situation (home) |
| `<leader>c` | most recent channel |
| `<leader>t` | tasks (my tasks view) |
| `<leader>d` | decisions log |
| `<leader>f` | daily focus |
| `<leader>D` | docs |
| `<leader>w` | workspace context |
| `<leader>p` | people |
| `<leader>a` | toggle AI pane (overlay, not a screen) |

---

## Insert Mode

When typing in any input field:

| Key | Behaviour |
| --- | --- |
| `Esc` | exit insert mode, return to navigation (does not dismiss overlay) |
| `Enter` | submit (last field) or newline (mid-field, context-dependent) |
| `Ctrl+Enter` | always insert newline |
| `Tab` | next field |
| `Shift+Tab` | previous field |

Mode indicator appears bottom-right while in insert mode:

```
  -- INSERT --                                         [Esc] navigate
```
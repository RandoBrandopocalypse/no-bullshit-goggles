---
name: show-your-work
description: "Keep a decision log for long, unattended, or multi-step work so the user can audit what happened without rereading everything. Use for autonomous runs, overnight work, or anything the user reviews after stepping away."
---

# Show your work

Keep one log per task. One row per decision, with these columns:

| time | phase | what was done | why | evidence | result |
|---|---|---|---|---|---|

- **Evidence** is a pointer (a link, a file name, an email subject, a listing ID), never a paragraph.
- **Result** is one of: kept, discarded, blocked, needs the user.
- Log decisions, not every small action.
- Log skipped steps with the reason.

## Handing it back

When the user asks what happened:

1. A reviewer bot that did not do the work reads the log and the conversation.
2. Reply with a short summary, then an **Attention** section listing the decisions that deserve his scrutiny, each pointing at its log row.
3. the user reads Attention first. He audits decisions, not the whole run.

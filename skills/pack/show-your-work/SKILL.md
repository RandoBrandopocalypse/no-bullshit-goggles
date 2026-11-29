---
name: show-your-work
description: "Keep a decision log for long, unattended, or multi-step work so the owner can audit what happened without rereading everything. Use for autonomous runs, overnight work, or anything the owner reviews after stepping away."
---
Requires: nothing platform-specific. Shared rules: [`../../../SPEC.md`](../../../SPEC.md).

# Show your work

Keep one log per task. One row per decision, with these columns:

| time | phase | what was done | why | evidence | result |
|---|---|---|---|---|---|

- **Evidence** is a pointer (a link, a file name, an email subject, a listing ID), never a paragraph.
- **Result** is one of: kept, discarded, blocked, needs the owner.
- Log decisions, not every small action.
- Log skipped steps with the reason.

## Handing it back

When the owner asks what happened:

1. A reviewer bot that did not do the work reads the log and the conversation.
2. Reply with a short summary, then an **Attention** section listing the decisions that deserve the owner's scrutiny, each pointing at its log row.
3. The owner reads Attention first. They audit decisions, not the whole run.

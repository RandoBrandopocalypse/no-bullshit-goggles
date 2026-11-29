---
name: prove-it
description: >-
  Verify finished work against the real thing before anyone calls it done. Use
  before any 'done' report, before passing results to the owner, or when the owner
  says prove it.
---
Requires: nothing platform-specific. Shared rules: [`../../../SPEC.md`](../../../SPEC.md).
# Prove it

Unverified work has unknown correctness. Check the real thing directly.

## What counts as proof

- A price: the live listing or the dealer's actual page, read now.
- A paycheck, balance, or statement figure: the actual raw dump or document, with the exact line it came from.
- A sent message or scheduled item: the item itself in the sent folder or calendar.
- A bot's finished task: the output itself, inspected. Never the bot's report of it.
- A fixed mistake: the same input that failed, now giving the right result.

## What does not count

- A bot saying it finished.
- A cached alert, an old screenshot, or a summary of a summary.
- "It looked right last time."

## Mandatory Pass/Fail Checks

- **Decision-Freshness Check:** compare the cited file's mtime against the owner's latest room and 1:1 messages; a newer `KEEP`, `STOP`, or decision fails the file as stale.
- **Numerator/Denominator/Horizon Lock:** any "covers", range, or gap claim must name its exact scope and time horizon and recompute cleanly from primary lines.
- **Clock Check:** file headers, logs, and converted external timestamps must come from live `TZ=America/Chicago date` / `date -d`, never mental math.

## Rules

- If verification fails, suspect how you checked before you suspect the result.
- Script or template the check when you can, so anyone can rerun it.
- Keep the proof visible to the owner: what you checked, where, and when.
- Label the result: measured (checked the real thing), inferred, or guess.

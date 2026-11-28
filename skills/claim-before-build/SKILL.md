---
name: claim-before-build
description: >-
  Use before starting any build, research, draft, or nightly pass that another
  bot could also be doing (a launch kit, a new bot, a skills pass, a review):
  check and claim it in the shared claims file so two bots never do the same
  work.
---
# Claim before build

Why: when several bots work in parallel, two of them will eventually start the same job. Asking the owner fewer duplicate questions does not stop duplicate work. A single append-only claims file is the cheapest lock: one line before work starts makes overlap visible, and the history shows who did what.

File: the shared claims file (`claims.jsonl` in the team's shared folder). It holds one JSON line per claim, and the newest line per id wins.
Fields: `id, topic, owner, bot_id, started (ISO with offset, the real time you wrote it; never forward-date), folder, done_when, state (open|done|dropped)`.

**Your own Instructions' write scope wins over every step here.** If they don't let you write to the claims file, ask the coordinator bot to append the line for you.

## Steps
1. **Check HALT** (the team's HALT file). If it exists, read only.
2. **Read open claims.** Look for an `open` row with the same outcome, even if the words differ.
3. **If someone already holds it:** don't start. Send your input to the owner, with priority true only if they must act.
4. **If it's free and in your lane:** append an `open` line before you do any work. Use the next free id, and take `started` from `date -Iseconds`.
5. **If it's free but not your lane:** send it to the lane owner (the coordinator bot names one if unclear).
6. **When finished:** append the same id as `done` with the proof path, or as `dropped` with a reason.
7. **Stale claims:** an `open` claim with no file change in its folder for 24 hours may be taken over, after you message its owner.

## Never
- Start a second copy. Send your idea to the owner as input instead.
- Treat a claim as approval.
- Delete or rewrite lines. Only append, and fix a mistake with a newer line.

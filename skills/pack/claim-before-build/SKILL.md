---
name: claim-before-build
description: >-
  Use before starting any build, research, draft, or nightly pass that another
  agent could also be doing (a launch kit, a new bot, a skills pass, a review):
  check and claim it in the shared claims file so two agents never do the same
  work.
---
Requires: nothing platform-specific. Shared rules: [`../../../SPEC.md`](../../../SPEC.md).
# Claim before build

Why: when several agents work in parallel, two of them will eventually start the same job. Asking the owner fewer duplicate questions does not stop duplicate work. A single append-only claims file is the cheapest lock: one line before work starts makes overlap visible, and the history shows who did what.

Protocol: the single claims spec in [`../../../SPEC.md`](../../../SPEC.md#3-claims-one-protocol), implemented by `claim_lock.py` from the companion `org-alignment` repo (`claim.sh` wrapper, or `python claim_lock.py` on any OS). Don't hand-write claim lines; the tool allocates ids, holds the lock and appends to `claims.jsonl`.
States: `open`, `released`, `done`, `dropped`.

**Your own Instructions' write scope wins over every step here.** If they don't let you write to the claims file, ask the coordinator agent to claim it for you.

## Steps
1. **Check HALT** (the team's HALT file). If it exists, read only (you may still release your own claims).
2. **Check:** `claim.sh check --topic "<outcome>" --owner <you> [--folder <path>]`. Look for an open claim with the same outcome, even if the words differ.
3. **If someone already holds it:** don't start. Send your input to the owner of that claim.
4. **If it's free and in your lane:** `claim.sh claim --topic ... --owner <you> --done-when "..." [--folder <path>]` before any work.
5. **If it's free but not your lane:** send it to the lane owner (the coordinator names one if unclear).
6. **Long jobs:** `claim.sh renew --id <id> --owner <you>` at least once a day so the claim doesn't go stale.
7. **When finished:** `claim.sh close --id <id> --owner <you> --state done --proof <path>` (or `--state dropped --reason ...`).
8. **Stale claims:** a claim with no heartbeat for 24 hours can be reclaimed by the next `claim`; message its owner first.

## Never
- Start a second copy. Send your idea to the owner as input instead.
- Treat a claim as approval.
- Delete or rewrite ledger lines or lock files by hand. Use the tool; it only appends.

# The Incinerator (Private Local Audit Log)

Everything that fails a gate (`SUCKER`, `STORY`, `CONTRADICTED_BY_PRIMARY`) enters **The Flue**
instead of vanishing into silent discard. The Incinerator never runs gates; it
consumes gate failures and converts them into an immutable, evidence-backed
ledger on the owner's own machine. It is strictly a private local audit log.

## Private by default

- The ledger and snapshots live in `.source-check/private/` (gitignored); `incinerator.visibility` is `private`, the only supported value.
- Burn Cards are **private notes for the owner**. A human must review every one. The agent never posts, never files, never reports, and never contacts a third party (`auto_post: false`, `auto_file: false`). The only destination is local (`references/destinations.md`).
- Local snapshots are self-attested evidence. Say so wherever they are cited.
- This is not legal advice, and the tool produces nothing meant for an outside party.

## Core Rules

1. **Burn Claims, Never Brands:** Target a specific, verbatim, falsifiable
   sentence—never subjective insults ("X is a scam").
2. **Never Slow the Verdict:** Runs post-`G7`. Default mode is `ask` (emits a
   single summary line at the bottom of the report).
3. **Strict Append-Only Event Log:** the private ledger (`incinerator.ledger_path`) accepts validated
   events (`BURN`, `CHORUS_INC`, `STATUS_UPDATE`) via `scripts/ledger_append.py`.
   Rows are never edited in place.
4. **Defamation & Retraction Hygiene:** Zero intent adjectives ("predatory,"
   "malicious"). If a source publishes a correction, append a `STATUS_UPDATE`
   event moving status to `dead` so the correction is recorded as loudly as the
   burn.

## Burn Grades (`B0`–`B4`)

- **B0 ASH** — Wrong or unfalsifiable hype, harmless, no external action.
  Logged so the agent never re-researches it.
- **B1 SMOLDER** — Misleading by omission or undisclosed framing, honest
  enough. Logged with `note` tag; no card emitted.
- **B2 BURN** — Specific, checkable false claim or materially hidden cost.
  Drafts a **Burn Card** (`<= 280` chars).
- **B3 FURNACE** — Participant is the revenue (fake rankings, fabricated track
  records, recruit economics). Drafts a private Burn Card for the owner.
- **B4 MELTDOWN** — Capital at immediate risk, unregistered securities/advice,
  or deceptive financial solicitation. Logs the row with its evidence and puts a
  one-line **do not act** warning at the top of the owner's report. Nothing is
  sent anywhere.

## Evidence Standard (Required for `B1+`)

1. Exact verbatim quote (verified via `verify_quote_in_dom`).
2. Verifiable snapshot: public archive URL (`capture_method: public`) or
   local SHA-256 HTML snapshot (`capture_method: local`) when blocked by 403/
   anti-bot headers. Evidence class must be explicitly labeled.
3. UTC timestamp accessed.
4. One-sentence contradiction pointing directly to a `S0` or `S2`
   artifact.
5. Right-of-reply check (whether a correction or disclosure exists at capture).

## Anti-Overburn Limits

- Hard cap of `burn_cap: 3` items at `B2+` per session (excess queued as
  `backlog`).
- `B0` is ledger-only and never surfaces in the owner's report.
- Never burn a source merely for being `S5` or boring; tier is not grade.

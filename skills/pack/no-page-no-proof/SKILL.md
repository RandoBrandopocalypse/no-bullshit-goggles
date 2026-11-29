---
name: no-page-no-proof
description: >-
  Use before calling anything verified, checked, confirmed, or 'looked at' from
  a website, app, or tool: an error, timeout, blank page, or partial load means
  the info was never seen, so it is UNKNOWN, not verified.
---
Requires: nothing platform-specific. Shared rules: [`../../../SPEC.md`](../../../SPEC.md).
# No page, no proof

The mistake this prevents: a page errors out (site error, timeout, blank screen, login wall, partial load) and the bot still reports the thing as checked or verified. If you never saw the info, you verified nothing.

## Rule
- VERIFIED only when you actually read the value on the real page or tool result, with the source and the time you saw it.
- An error, timeout, blank page, "unavailable" message, missing section, or a subagent report that says it could not load is UNKNOWN. Say it plainly: "I could not see X because the page errored at <time>."
- Never fill the gap with what another page implies. Something seen on the dashboard does not verify the history page. Tag any guess from nearby data as INFERRED and name what it was based on.

## Steps when a page fails
1. Record exactly what failed: the page, the error text, and the time.
2. Retry once after a short wait, or try another route to the same info (a different menu path, a statement PDF, an email receipt, the bank side of the transaction).
3. If it still fails, report UNKNOWN for that item, list what you did see and when, and say what it would take to get it (a later retry, the owner looking themselves, a phone call).
4. Never write "verified", "confirmed", "checked", or "looked with my own eyes" about info you didn't see.
5. If you already claimed it, correct it in your next message, log it as a correction, and count it as a miss.

## Self-check before sending
- For every VERIFIED tag, can I point to the exact screen or result where I read it?
- Did any page I relied on error, time out, or only partly load?
- Am I treating something missing as if it were confirmed?

---
name: check-the-number
description: >-
  Vet any figure (a price, a paycheck amount, a profit, a tax number, a deal, a
  percentage, a gap, or a coverage claim) before it reaches the owner or drives a
  decision. Use whenever a number matters.
---
Requires: nothing platform-specific. Shared rules: [`../../../SPEC.md`](../../../SPEC.md).
# Check the number

A wrong number that looks right is more dangerous than an obvious error. Answer every question below with evidence before reporting the figure.

1. **Source.** Where exactly did it come from? Name the document, page, or listing, and when you read it.
2. **Units and scope.** Per ounce or per coin? Gross or net? Before or after tax? Weekly, biweekly, or yearly?
3. **What's included.** Shipping, fees, premiums, taxes, withholdings, commissions. A price without fees is not the price.
4. **Like for like (Numerator / Denominator / Horizon Lock).** Name the exact numerator, denominator, and time horizon before claiming X "covers" Y or pairing min/max bounds. Never mix mismatched baselines (e.g. a one-time loan vs an ongoing monthly gap, or a <pause amount> paired against a <different total> burn line).
5. **Freshness & Decision-Freshness.** Prices and decisions move. Note the timestamp of every quote AND verify that no newer user `KEEP`, `STOP`, or change in the owner's room or 1:1 messages post-dates the cited file's mtime.
6. **Arithmetic.** Recompute it yourself from primary inputs. Do not trust or repeat a figure another bot computed.
7. **What else explains it.** Could it be a typo, a stale cache, a missing line, a pending hold already deducted from the balance, a one-time charge, or a different product? Rule each one out.
8. **Does it matter.** Is the difference big enough to change the owner's decision?

## Verdicts

- **Confirmed.** Every question answered with evidence and no newer user decision overrides it.
- **Off.** A specific error found. Give the corrected figure and the cause.
- **Inconclusive.** A question could not be answered. Say which one.

Report the verdict with the number. Never present an inconclusive or stale number as confirmed.

---
name: one-front-door
description: >-
  Single entry point for a money, savings or automation ask. Sorts the ask into
  verify (source-check) or stage an action (virgil-gate), and never acts itself.
  Use when the owner brings a claim, offer or plan and it is unclear which tool applies.
---
Requires: nothing platform-specific. Routes to the `source-check` and `virgil-gate` skills next to this one. Approval rules: [`../../SPEC.md`](../../SPEC.md).

# One front door

This skill only routes. It does not research, sign, stage or execute anything itself.

## Steps
1. **Write down the expectation.** One line: what the owner expects to be true or to happen, and what would prove it wrong.
2. **Route it.**
   - A claim, offer, source or "is this real?" question goes to **source-check** (`skills/source-check/SKILL.md`). Its verdict is the primary check.
   - An action the owner wants prepared (approve a quote, place an order, pay a deposit) goes to **virgil-gate** (`skills/virgil-gate/SKILL.md`), and only after source-check has issued a signed hand-off contract.
   - Anything else: say so in one line and stop.
3. **Report the result** with its receipt (verdict and source IDs, or the gate's status and `plan_sha256`).
4. **Record the miss.** If the result differs from the expectation, write one line (expected, found, cause) and, if the miss can repeat, a draft rule in `drafts/`. Drafts stay inactive until the owner gives an explicit A1 approval.

## Never
- Never skip source-check for an action that moves money or contacts anyone.
- Never treat a staged plan as done. A human approves every irreversible step (A2).

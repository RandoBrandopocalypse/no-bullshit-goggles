---
name: virgil-gate
description: >-
  Stage-only gate for an action that matters. Runs the sibling virgil-gate CLI on a signed
  source-check hand-off contract plus a request, and reports STAGED, GAP_REQUIRED or REFUSED.
  Never executes. Use after source-check has verified the rule and the owner wants a plan prepared.
---
Requires: Python 3.10+ and a checkout of the `virgil-gate` repo (standard library only). Approval rules: [`../../SPEC.md`](../../SPEC.md).

# virgil-gate (entry skill)

This skill is a thin wrapper. The real checks live in the `virgil-gate` repo's code and tests; this file only tells an agent how to call it.

## Steps
1. Make sure you hold a signed `source-check.handoff/1` contract from source-check (`python3 scripts/contract_validate.py <contract> --agent-tools read,compute,stage` here must pass first).
2. Write the request JSON: the contract's `verification_id`, `bindings` for every `null` parameter, the actions, and each dependency with `verified: true`, a `source_id` and a timezone-aware `checked_at`.
3. From the virgil-gate checkout, run:
   `python3 -m virgil_gate stage --contract <contract.json> --request <request.json> --key-env <ENV_NAME>`
   The HMAC key is read from that environment variable. Never put a key in a file or in chat.
4. Read the one JSON result and report it as is:
   - `STAGED` (exit 0): a plan plus `plan_sha256` and `requires_human_ack: true`. Show it to the owner; nothing has run.
   - `GAP_REQUIRED` (exit 2): list exactly what a person must fill in. Do not guess values.
   - `REFUSED` (exit 3) or `INPUT_ERROR` (exit 4): report the code and stop.

## Never
- Never execute, pay, send or post. The gate stages only, and so does this skill.
- Never edit a contract to make it pass. A changed contract fails its signature by design.

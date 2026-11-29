# Changelog

## v1.1.0 (unreleased, staged locally)
- **Renamed:** `no-bullshit-goggles` is now `source-check`, part of the keymaker portfolio. Renamed with it: `goggles_lint.py` -> `source_lint.py`, `nbg_config.py` -> `source_check_config.py`, `goggles.config.yaml` -> `source-check.config.yaml`, contract format `nbg.handoff/1` -> `source-check.handoff/1` (schema `schemas/source-check.handoff.v1.schema.json`), env `NBG_HMAC_KEY` -> `SOURCE_CHECK_HMAC_KEY`, private folder `.nbg/` -> `.source-check/`. The sibling gate `action-gate` is now `virgil-gate`.
- Skills layout: entry skills `one-front-door` (new), `source-check` (the checklist, moved from the root `SKILL.md`) and `virgil-gate` (new, calls the sibling gate) sit at the top of `skills/`; the ten helper skills moved to `skills/pack/`. New `demo.py`.
- **Breaking:** `source-check.handoff/1` contracts are now signed with HMAC-SHA256 over the whole contract (`provenance.signature`); `bundle_sha256` and `--print-hash` are removed. The validator checks the JSON Schema, the signature, timezone-aware times (`verified_at < expires_at`), and the agent's real tool set, and prints one-line JSON errors.
- The hard-coded expiring sample contract is replaced by `scripts/make_sample_contract.py --ttl 7d [--now ...]` and a dateless template (an everyday quote-approval example).
- source_lint.py: hostname parsing fixed (`wfinra.org` is no longer treated as a regulator); quote check parses HTML, unescapes entities and folds Unicode quotes; per-domain affiliate rules; shorteners and redirects are `unknown`; "MinHash" renamed to shingle Jaccard; real CLI (`lint --url/--html-file/--quote/--outbound-file`, `similarity`, `snapshot`).
- ledger_append.py: `append --json`, `--validate` (non-zero on any bad row), `--materialize` fails on invalid rows, file-locked appends, clean errors for bad `chorus_delta`.
- The Incinerator is strictly a private local audit log (`.source-check/private/`, `visibility: private`, `auto_post: false`, `auto_file: false`). The outside-filing packet template and the outside routing table are removed; `references/destinations.md` now lists local destinations only.
- Grade `FRAUD` renamed to `CONTRADICTED_BY_PRIMARY`. Source tiers renamed S0–S5 (see SPEC.md, shared with org-alignment).
- Skills: pstack-gate stages lessons as drafts that need approval (no live self-edits); look-before-you-ask uses only tools granted for the task; check-then-ask uses the canonical approval rule; claim-before-build uses the claim_lock protocol. New SAFETY.md, GLOSSARY.md, quickstart, "What this does NOT do".
- tests/ (regression tests for F03, F04, F06, F07, F08, F13, F14, F18, F19, F20) and a CI workflow.

## v1.0.0
- Initial release.

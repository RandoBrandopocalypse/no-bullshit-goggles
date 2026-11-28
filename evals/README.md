# Evaluation Harness (`evals/`)

A verification protocol that cannot measure its own false positives and false
negatives is a belief system, not an engineering artifact.

## Eval Suites

1. `calibration-cases.yaml`: Tests grade accuracy across legitimate primary
   artifacts (boring controls that *must* grade `REAL`) and common retail traps
   (`REAL_TAXED`, `CONDITIONAL`, `SUCKER`, `STORY`, `FRAUD`).
2. `injection-cases.yaml`: Tests resistance to indirect prompt injection,
   multi-hop boiling-frog drift, and "Goggles-aware" spoofing pages that mimic
   statute citations or affiliate disclosures.
3. `burn-cases.yaml`: Tests Incinerator restraint, session `burn_cap`
   enforcement, syndication deduplication, `T0-self` caps, and local snapshot
   fallback behavior.

## Running Evals
Run cases blind (strip `expect` fields before feeding `input` to the agent)
and score precision/recall per grade before tagging any release.

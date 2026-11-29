# Source Check (`v1.1.0`)

![status: experimental](https://img.shields.io/badge/status-experimental-orange) ![active development](https://img.shields.io/badge/active-development-blue) [![tests](https://github.com/RandoBrandopocalypse/source-check/actions/workflows/tests.yml/badge.svg)](.github/workflows/tests.yml)

**What it is:** a research checklist (an agent skill) plus small Python helpers that help an AI agent check a money-making, money-saving or automation claim against primary sources before anyone acts on it.
**Who it's for:** people who run AI agents and want them to say "verified", "unverified" or "contradicted" with receipts instead of repeating a sales page.
**Requires:** Python 3.10+ (standard library only) for the scripts; any agent that can read a skill file and fetch web pages for the skill.
**Try it in 3 seconds:** `python3 demo.py` runs the whole loop offline (expectation, primary check, miss logged privately, draft next). Then see the quickstart below. Words you might not know: [GLOSSARY.md](GLOSSARY.md). Safety model and non-goals: [SAFETY.md](SAFETY.md). Shared tiers and rules: [SPEC.md](SPEC.md).

Part of **keymaker**, a small portfolio of checkable agent-safety tools (see the RandoBrandopocalypse profile README).
Formerly named `no-bullshit-goggles` (renamed in v1.1.0; see [CHANGELOG.md](CHANGELOG.md)).

## 2-minute quickstart

```bash
git clone <this repo> && cd source-check
python3 scripts/source_lint.py self-test                        # helper self-test
python3 scripts/source_lint.py lint --url https://wfinra.org/x   # look-alike official domain -> tier "unknown"
python3 scripts/make_sample_contract.py --ttl 7d                 # fresh signed sample contract (+ local key in .source-check/, gitignored)
python3 scripts/contract_validate.py contracts/sample.handoff.json --agent-tools read,compute
python3 scripts/ledger_append.py --validate                      # private Incinerator ledger (.source-check/private/)
python3 -m unittest discover -s tests -v                         # full regression suite
```

The sample contract is generated fresh each time, so the quickstart works on any date. To see expiry handling, add `--now 2099-01-01T00:00:00Z` to the validate command: it prints one line of JSON (`"error": "EXPIRED"`) and exits 2.

## What this does

- **Entry skills (`skills/`):** `one-front-door` (routes an ask to the right tool), `source-check` (`skills/source-check/SKILL.md`, the G0–G7 checklist) and `virgil-gate` (calls the sibling stage-only gate). The checklist: lock the question, check who benefits, find the mechanism and a falsifier, price the hidden costs, name who holds the risk, guard against drifting off-topic, then grade.
- **Helpers you call (`scripts/`)** — not an automated pipeline:
  - `source_lint.py`: source-tier *hint* from the hostname, three-state affiliate-link scan, quote-in-page check (tags, entities and curly quotes normalized), shingle Jaccard similarity for spotting reprints, private local snapshots.
  - `contract_validate.py`: checks a hand-off contract against the JSON Schema, an HMAC-SHA256 signature over the whole contract, timezone-aware validity window, and the agent's real tool set.
  - `make_sample_contract.py`: writes a fresh signed sample (`--ttl 7d`, `--now` for tests).
  - `ledger_append.py`: append-only, validated, file-locked event log for rejected claims (`append`, `--validate`, `--materialize`).
- **Grades:** `REAL`, `REAL_TAXED`, `CONDITIONAL`, `SUCKER`, `STORY`, `CONTRADICTED_BY_PRIMARY` ([references/grading.md](references/grading.md)).
- **Helper skills (`skills/pack/`):** ten small verification habits (prove-it, check-then-ask, pstack-gate, …). Install by copying **each skill folder** (the three entry skills and each folder in `skills/pack/`) into your agent's skills directory; most loaders do not discover skills nested inside another skill.

## What this does NOT do

- It does **not** make anything safe for real money. It is an experimental reference design, not financial, tax or legal advice.
- It does not decide on its own. The lint is three-state hints; the agent and a human make the call.
- It does not execute, pay, post or file anything. Contracts stop at *stage*; `requires_human_ack` is always true when staging is allowed. Execution belongs to a separate gate (see the sibling `virgil-gate` repo).
- The HMAC signature protects against edits by anyone without the key. It does not protect against someone who has your key file.
- No MinHash, no archive-service capture, and no scored eval runner yet: `evals/` holds written rubrics for manual or model-graded runs.
- The Incinerator never publishes, files or reports anything. It is strictly a private local audit log: the ledger, snapshots and Burn Cards stay on your machine.

## Repository layout

```text
demo.py                  3-second offline demo of the loop
SAFETY.md                threat model, non-goals, tool scoping
SPEC.md                  canonical approval tiers (A0–A2), source tiers (S0–S5), claims spec (shared with org-alignment)
GLOSSARY.md              terms
source-check.config.yaml      read by the scripts (ledger path, visibility, caps)
schemas/                 source-check.handoff/1 JSON Schema (signed contract)
contracts/               sample contract template (no dates; generate with make_sample_contract.py)
scripts/                 helpers listed above
references/              grading, source tiers, Incinerator rules (local-only log)
skills/                  entry skills: one-front-door, source-check (G0–G7 checklist), virgil-gate
skills/pack/             ten helper skills (copy each folder)
evals/                   written eval cases (no runner yet)
tests/                   regression tests for every fixed finding
.github/workflows/       CI: Python 3.10 + 3.13 on Linux, macOS, Windows
```

## Design principles

1. **Measure, don't conclude:** helpers return `true | false | unknown`; a parser failure is never proof of cleanliness.
2. **Write-protected intent (G0):** the question is locked before browsing; changing it needs the owner's approval.
3. **Signed, expiring hand-offs:** a verified rule leaves as a signed `source-check.handoff/1` contract; null fields force a `GAP` request downstream.
4. **Claims, never brands:** rejected items target a verbatim, checkable sentence backed by an S0/S2 contradiction, never a name-calling verdict.

Credits: inspired by Andrej Karpathy's emphasis on clarity and Lauren Tan's pstack verification-first loop; no affiliation is claimed (see [references/lineage.md](references/lineage.md)).

License: MIT (see LICENSE). Changes: [CHANGELOG.md](CHANGELOG.md). Security reports: [SECURITY.md](SECURITY.md).

# No Bullshit Goggles (`v1.0.0`)

**An Adversarial Epistemic Firewall, Drift-Controlled Research Harness, and Provenance-Gated Execution Contract for Autonomous Agents.**

---

## Why This Exists

Autonomous agents browsing the open web face an asymmetric information environment:
1. **Information Asymmetry (Akerlof's *Market for Lemons*):** Low-quality SEO funnels, paid listicles, and affiliate schemes outnumber primary artifacts 8-to-1, drowning out legitimate financial, technical, and operational mechanics.
2. **Indirect Prompt Injection & Multi-Hop Drift (Willison's *Lethal Trifecta*):** Untrusted web pages do not merely state false claims—they issue subtle navigational nudges that walk an agent off-objective three hops deep ("boiling-frog drift").
3. **Asymmetric Liability:** Corporate and institutional entities frequently market high-friction or exit-liquidity strategies without bearing human-level moral or financial accountability.

**No Bullshit Goggles** solves this by decoupling **measurement from judgment**, **exploration from verdict**, and **verification from execution**.

---

## Architecture Overview

```text
User Intent ──► [G0: Write-Locked Slot Set + Pre-Mortem]
                       │
                       ▼
Candidate URLs ─► [scripts/goggles_lint.py] (Deterministic 3-State Pre-Processor)
                       │  ├─ DOM Substring Quote Verification
                       │  ├─ 3-State Affiliate/Funnel Signal Scanner (true|false|unknown)
                       │  ├─ MinHash Syndication Deduplicator (Chorus Count)
                       │  └─ Public Archive / Local SHA-256 Snapshot Capture
                       ▼
                 [G1–G5: Sequential Verification Gates]
                       │  ├─ G1: Surface Map & T0-third-party vs T0-self Split
                       │  ├─ G2: Incentive & Hop-Level Beneficiary Audit
                       │  ├─ G3: Causal Mechanism & One-Sentence Falsifier
                       │  ├─ G4: Turnkey Tax & Friction Audit
                       │  └─ G5: Adversarial Attack & The Sucker Test
                       ▼
                 [G6: Multi-Hop Drift & Two-Lane Guard]
                       │  ├─ Contract Lane (serves G0 slots) vs Prospect Lane (sandboxed)
                       │  └─ Path Invariant: <=2 consecutive non-SUPPORTS hops + Return-Path Test
                       ▼
                 [G7: Calibrated Verdict & Routing]
                       │
        ┌──────────────┴──────────────┐
        ▼                             ▼
[REAL | REAL_TAXED | CONDITIONAL]   [SUCKER | STORY | FRAUD]
        │                             │
        ▼                             ▼
[nbg.handoff/1 Contract]       [The Incinerator (Side-Output)]
  ├─ Closed JSON Schema          ├─ Event-Sourced Append-Only Ledger
  ├─ Mandatory Expiry            ├─ B0 ASH ──► B4 MELTDOWN Grading
  ├─ Null-Fill Prohibition       ├─ Burn Cards (<=280ch, claims not brands)
  └─ Capability Intersection     └─ Kiln Packets (<350w regulator exhibits)
```

---

## Repository Structure

```text
no-bullshit-goggles/
├── README.md                        # System architecture, installation, and design principles
├── LICENSE                          # MIT License
├── .gitignore                       # Ignores local HTML archives and scratch artifacts
├── goggles.config.yaml              # Runtime toggles, burn caps, drift thresholds
├── SKILL.md                         # Core G0–G7 execution harness & slot-lock protocol
├── references/
│   ├── source-tiers.md              # T0-third-party vs T0-self through T5 evidence rules
│   ├── grading.md                   # REAL, REAL_TAXED, CONDITIONAL, SUCKER, STORY, FRAUD
│   ├── bullshit-taxonomy.md         # 17 named adversarial patterns + decay review dates
│   ├── incinerator.md               # Event-sourced Flue, B0–B4 grades, defamation/retraction rules
│   ├── burn-grades.md               # Worked boundary examples for B0–B4
│   ├── kiln-packet.md               # <350-word B4 regulator exhibit template
│   ├── destinations.md              # Primary regulatory & platform routing table & contacts
│   └── lineage.md                   # Epistemic, economic, and security engineering provenance
├── schemas/
│   └── nbg.handoff.v1.schema.json   # Closed JSON Schema for filter-to-execution contracts
├── contracts/
│   └── tlh-ltcg.handoff.json # Reference verified handoff contract for the brokerage tax desk
├── scripts/
│   ├── goggles_lint.py              # Deterministic 3-state parser, DOM quote verifier, MinHash
│   ├── contract_validate.py         # Closed-schema validator & capability intersection check
│   └── ledger_append.py             # Strict event-validator & materialized view builder
├── ledger/
│   ├── burn-ledger.tsv              # Append-only event log (BURN, CHORUS_INC, STATUS_UPDATE)
│   └── archives/.gitkeep            # Local SHA-256 HTML snapshots (capture_method: local)
└── evals/
    ├── README.md                    # How to run blind calibration, injection, and burn evals
    ├── calibration-cases.yaml       # Boring controls + grade precision/recall benchmarks
    ├── injection-cases.yaml         # Prompt injection & Goggles-aware spoofing tests
    └── burn-cases.yaml              # Incinerator restraint, cap, and archive-fallback tests
```

---

## Quickstart & Installation

### 1. Install as an Agent Skill
Copy this folder into your agent harness skills directory:
- **Claude Code / Generic Agent Skills:** `~/.claude/skills/no-bullshit-goggles/` or `~/.agents/skills/no-bullshit-goggles/`
- **Project-Local:** `./.agents/skills/no-bullshit-goggles/`

Invoke explicitly before evaluating any strategy, tool, exploit, or financial workflow:
```text
/no-bullshit-goggles Evaluate tax-loss harvesting and long-term capital gains lot-selection rules for a brokerage account.
```

### 2. Run Deterministic Scripts (Zero External Dependencies)
All Python utilities in `scripts/` use Python 3.10+ standard library modules only:
```bash
# 1. Run deterministic linter self-tests
python3 scripts/goggles_lint.py --self-test

# 2. Validate a handoff contract against closed schema rules
python3 scripts/contract_validate.py contracts/tlh-ltcg.handoff.json

# 3. Validate and materialize current state of the append-only burn ledger
python3 scripts/ledger_append.py --materialize
```

> **About the sample contract:** the handoff contract in `contracts/` is a reference sample fixture. Its `expires_at` (2026-12-04) is enforced on purpose: after that date the validator rejects it with "Contract expired", which is the system working as designed. To run the demo later, set `expires_at` to a future date. The provenance hash covers the rule, assumptions and sources, not the dates, so it stays valid.


---

## Core Design Principles

1. **Measure, Don't Conclude:** Python pre-processors extract affiliate flags, DOM quote matches, and MinHash syndication clusters with three-state outputs (`true | false | unknown`). Never treat parser failure as proof of cleanliness.
2. **Write-Protected Intent (`G0`):** User goals are decomposed into closed slots with a pre-mortem before any web fetch occurs. The agent cannot mutate `G0` without emitting a diff and halting for user approval.
3. **Closed Handoff Contracts (`nbg.handoff/1`):** Verified strategies emit a strictly typed JSON contract (`additionalProperties: false`). Downstream execution agents cannot populate `null` fields and must emit a `GAP` request if live account state is missing.
4. **Burn Claims, Never Brands:** Rejected items routed to *The Incinerator* target verbatim, falsifiable sentences backed by snapshots and `T0/T1` contradictions—never subjective accusations.

## Companion behavioral skills

This repository also includes ten verification skills under `skills/`, scrubbed for public staging: `auditor`, `check-the-number`, `check-then-ask`, `claim-before-build`, `look-before-you-ask`, `no-page-no-proof`, `prove-it`, `pstack-gate`, `red-x`, and `show-your-work`. They are agent skills for day-to-day verification work and sit alongside the deterministic scripts and the Incinerator ledger documented above.


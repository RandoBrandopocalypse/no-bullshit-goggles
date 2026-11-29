# Source tiers & evidence rules

The canonical source-tier table (S0–S5) and its hard rules live in [`../SPEC.md`](../SPEC.md#2-source-tiers-s0--s5). This page adds how the Source Check apply them.

## How the Source Check use the tiers

1. **S1 cap:** a claim supported *only* by `S1` without `S0` or `S2` corroboration cannot grade higher than `CONDITIONAL`.
2. **Strength of chain:** a claim is only as strong as its highest-tier primary support, never its volume of `S5` reprints.
3. **Hypothesis vs. closure:** `S5` sources can open a hypothesis; they can never close one. `S3`/`S4` can support but never be the only support.
4. **Undisclosed commercial demotion:** any source with an undisclosed affiliate or commercial interest is demoted one full tier (floor `S5`).
5. **Evidence class separation:** public archive URLs (`capture_method: public`) and local SHA-256 snapshots (`capture_method: local`, self-attested) are different evidence classes and must never be conflated in reports or ledger rows.

`scripts/source_lint.py` only emits a *hint* (`S0` regulator allowlist, `S1` the entity's own domain, otherwise `unknown`). The agent assigns the final tier.

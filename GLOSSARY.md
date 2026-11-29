# Glossary

| Term | Meaning |
|---|---|
| **A0 / A1 / A2** | Approval tiers: A0 needs no approval (read, draft); A1 internal changes need the owner's own yes in a direct chat; A2 external or irreversible actions need the owner's own yes in a direct chat with the acting agent. See [SPEC.md](SPEC.md). |
| **S0 – S5** | Source tiers, from neutral primary (S0) to monetized or unverified (S5). See [SPEC.md](SPEC.md). |
| **G0 – G7** | The eight steps of the Goggles checklist in `SKILL.md`, from locking the question (G0) to the verdict (G7). |
| **B0 – B4** | Burn grades for rejected claims in the Incinerator, from harmless hype (B0) to money at immediate risk (B4). |
| **Grade** | The verdict: REAL, REAL_TAXED, CONDITIONAL, SUCKER, STORY, CONTRADICTED_BY_PRIMARY. |
| **Turnkey tax** | The hidden cost of a "turnkey" offer: fees, upkeep, tax drag, lock-in. |
| **Sucker test** | Name who absorbs the risk. If it is the person asking, the grade is SUCKER. |
| **Falsifier** | One sentence describing what observation would prove the claim wrong. |
| **Chorus** | Many sites repeating the same text; counted with shingle Jaccard similarity. |
| **Shingle Jaccard** | Overlap of 5-word sequences between two texts (exact, not MinHash). |
| **Hand-off contract** | A signed JSON file (`nbg.handoff/1`) that passes a verified rule to an execution agent. |
| **GAP** | A request for missing live data. Null contract fields must produce a GAP, never a guess. |
| **Stage** | Prepare an action for a human to approve; never execute it. |
| **The Incinerator / Flue** | The private, append-only log of rejected claims, plus draft Burn Cards. |
| **Burn Card** | A short draft (≤280 chars) stating a checkable false claim. Draft only. |
| **Kiln packet** | A short draft exhibit list for a regulator. A human decides whether to file. |
| **Owner** | The human the agents work for. |
| **Coordinator / chief of staff** | The agent that routes work and asks between other agents. |
| **1:1** | A direct chat between the owner and one agent (not a group room). |
| **HALT** | A file whose presence tells every agent to stop writing. |
| **Claim** | A lock on a piece of work so two agents don't do it twice (see SPEC.md §3). |

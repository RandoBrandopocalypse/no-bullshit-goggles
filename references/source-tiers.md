# Source Tiers & Evidence Rules

## Tier Hierarchy

- **T0-third-party (Neutral Primary):** Statutes, IRS publications (e.g., Pub 550),
  SEC/FINRA rules, court dockets, peer-reviewed mathematical proofs, open-source
  reference specifications.
- **T0-self (Self-Interested Primary):** Vendor fee schedules, fund
  prospectuses, broker API docs, official marketing terms. *Authoritative on
  what the entity states, blind to unstated friction or competing alternatives.*
- **T1 (Primary-Adjacent):** Regulatory enforcement actions, audited financial
  statements, official versioned changelogs.
- **T2 (Named Practitioner):** Verifiable track record, disclosed positions,
  publishes failures alongside wins.
- **T3 (Editorial Press):** Named editors, formal corrections policy, no
  pay-to-play ranking.
- **T4 (Monetized Secondary):** Affiliate listicles, SEO explainers, paid
  newsletters, sponsored video essays.
- **T5 (Unverified Social):** Forum posts, anonymous screenshots, social replies.

## Hard Rules

1. **T0-self Cap:** A claim supported *only* by `T0-self` without
   `T0-third-party` or `T1` corroboration cannot grade higher than `CONDITIONAL`.
2. **Strength of Chain:** A claim is only as strong as its highest-tier primary
   support, never its volume of `T4/T5` reprints.
3. **Hypothesis vs. Closure:** `T4` and `T5` sources can open a hypothesis;
   they can never close one.
4. **Undisclosed Commercial Demotion:** Any source with an undisclosed
   affiliate or commercial interest is demoted one full tier.
5. **Evidence Class Separation:** Public archive URLs (`capture_method: public`)
   and local HTML SHA-256 snapshots (`capture_method: local`) are distinct
   evidence classes and must never be conflated in reports or Kiln Packets.

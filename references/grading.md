# Grading Rubric & Hard Bars

## Grades

- **REAL:** Mechanism holds, `S0` or `S2` support exists, Turnkey
  Tax is named and low/acceptable, falsifier defined and untriggered, and user
  seat is not exit liquidity.
- **REAL_TAXED:** Mechanism holds, but Turnkey Tax (fees, maintenance, tax
  drag, or operational friction) is significant. Adopt only under explicitly
  stated conditions.
- **CONDITIONAL:** Mechanism holds only when specific runtime or structural
  conditions are met (or source support is capped at `S1`). State the
  exact conditions.
- **SUCKER:** Mechanism may be mathematically or operationally real, but the
  person in the user's seat absorbs uncompensated tail risk or acts as exit
  liquidity. *Real != safe at your seat.*
- **STORY:** Plausible narrative with no causal mechanism, no falsifier, or no
  primary support. Revisit only if primary evidence emerges.
- **CONTRADICTED_BY_PRIMARY:** Mechanism contradicts primary math/law, hides material costs by
  design, or derives revenue from recruiting participants rather than the
  stated activity.

## Hard Grading Bars

1. **No Falsifier Ceiling:** Nothing above `STORY` without both a named causal
   mechanism and a one-sentence falsifier.
2. **Primary Support Ceiling:** Nothing above `CONDITIONAL` without a
   `S0` or `S2` source.
3. **Sucker Override:** `SUCKER` overrides `REAL` and `REAL_TAXED` whenever exit-
   liquidity or asymmetric risk transfer holds.
4. **Gate Disagreement Rule:** If two gates conflict, report the conflict and
   hold the lower grade.
5. **Unproven vs. Disproven:** Unproven claims grade `CONDITIONAL` or `STORY`;
   only actively disproven or structurally contradictory claims grade `CONTRADICTED_BY_PRIMARY`.

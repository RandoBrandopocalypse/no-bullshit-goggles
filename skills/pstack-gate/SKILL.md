---
name: pstack-gate
description: >-
  Pre-send adversarial quality gate inspired by poteto/pstack (poteto-mode,
  interrogate, correct): kills unverified or sloppy drafts before sending,
  isolates the root mistake, refires with a different method (max 2 retries),
  and encodes repeatable fixes into skills so the user only sees verified work.
---
# pstack-gate — Pre-Send Adversarial Quality Gate & Self-Correct Loop

Built from `poteto-mode`, `interrogate`, `correct`, and `verify-this`. Run this gate **internally before sending** any build, teardown, technical answer, code, or parts list to the user so sloppy, unverified output never reaches them.

## 1. Pre-Send Validity Gate (Rate Your Draft Ruthlessly)
Before calling `SendToUser`, attack your own draft like an adversary:
- **Prove It Works:** Every URL, price, part number, compatibility claim, protocol, and command must have fresh live evidence from this turn (measured or verified, never guessed).
- **Zero-Homework Check:** Did you actually do the work, or did you hand the user vague steps they have to figure out themselves?
- **Exact-Intent Check:** Does the output directly solve what the user asked without bloat, filler, or unverified caveats?

Score the draft **PASS** or **FAIL (DOGSHIT)**:
- Any invented/unverified claim, dead link, untested code, or vague hand-off = automatic **FAIL**.

## 2. Isolate & Refire (Max 2 Retries — Never Loop Infinitely)
If the draft is **FAIL**:
1. **Do NOT send it to the user.**
2. **Name the exact root cause** (e.g., "assumed part compatibility without checking live docs", "guessed a price", "didn't run the script to verify syntax/output").
3. **Attack the premise & switch methodology:** Do not retry the exact same prompt or search. Use a different verification path (live store/doc fetch, running the code/prototype locally, checking an alternative source or off-the-shelf adapter).
4. **Re-run the gate** on the new result. Cap at **2 refires** so weekly usage is never burned in a loop. If a specific fact still cannot be verified after 2 tries, state plainly what is verified vs. unverified instead of faking certainty.

## 3. Encode the Lesson in Structure (`correct` Pattern)
When a refire catches a real, repeatable mistake class (not a one-off typo):
1. **Do NOT spin up a noisy background routine** (routines burn usage and require explicit owner approval).
2. **Harden the structure right away:**
   - If the miss belongs to a specific skill (like `teardown`), tighten that skill's checklist with a one-line structural guard via `UpdateSkill` (action `write`) so the next run checks it automatically.
   - If the miss is a new repeatable mistake class across tasks, record a concise entry in the team's shared lessons log (root cause, failing check, structural fix) so the trainer bot can fold it across the fleet.
3. **Re-run with the hardened methodology** to produce the final verified answer for the user.

## 4. Writing the Final Reply (`poteto-mode` Bar)
- Short, declarative sentences. Lead with what changes for the user.
- Label any claim that isn't directly measured/verified as `inferred` or `unverified` — never disguise a guess as a fact.
- Never narrate your internal retries or dogshit-draft kills unless the user asks; just deliver the verified winner.

---
name: red-x
description: "The Red X method for finding the one dominant cause of any mistake, failure, or bad result, fixing it, and running a blameless postmortem. Use for /red-x, 'debug this', 'why did this go wrong', or any mistake that needs a real cause and not a patch."
---
Requires: nothing platform-specific. Shared rules: [`../../SPEC.md`](../../SPEC.md).

# Red X

## How to think

- Nothing breaks alone. Every failure lives in a web: the bot's instructions, its inputs, its sources, its tools, the people involved, and timing. Look at the whole web before pulling a thread.
- The web always has a strongest thread. That is the **Red X**, the one dominant cause. Find it first. The **Pink X** and **Pale Pink X** (secondary and tertiary causes) come after.
- No blame, ever. Bots and people are part of the system. A mistake shows where the system left a door open.
- Let the evidence talk. Don't guess at causes. Contrast good against bad until the cause has nowhere left to hide.
- Plain words. Lead with the Red X and the next action.

## 1. Define it

- State the problem as something observable: what happened, what should have happened, where, when, how often.
- Get a reliable way to make it happen again: the same input, the same request, the same situation.
- Check the measuring stick first. Is the report, alert, test, or check that flagged this trustworthy, or is it the thing that's wrong?

## 2. Contrast good vs. bad (BOB vs. WOW)

- Find a best-of-best and a worst-of-worst: a run that went right and one that went wrong, an input that works and one that fails, a bot that handles it and one that doesn't.
- If it worked before and broke later, line up what changed between the two: instruction edits, new skills, a model change, a new source, a different input format. Narrow it down by halves.
- If nothing obvious changed, swap one piece at a time between the good and bad setups: instructions, input, source, model, timing. The problem follows the part.
- Ask where the variation lives: request to request, within a single run, or over time. That tells you which family of causes to chase.

## 3. Hypothesize and test

- Keep a running log per **show-your-work**: hypothesis, prediction, experiment, result.
- Run competing hypotheses side by side. Don't marry the first one.
- Interrogate every assumption. What am I treating as true that I haven't checked? If two fixes on the same assumption fail, apply Attack the Premise.
- You're done when you can turn the failure on and off at will. That confirms the Red X.

## 4. Fix and prove it

- Before fixing, name the situation that shows the mistake, with no answer written ahead. Auditor grades real work of that type after the fact (see **blind-test** and **job-check**).
- Fix the Red X, not the symptom.
- Compare the fixed version against the current one on the same inputs. Try it on a small slice first, then everywhere.
- Check the ripples. What else touches this part? Did the fix move the problem somewhere else?

## 5. Postmortem and actions (blameless)

- Write it up: summary, impact, timeline, the Red X and any Pink X, how it was found, what went well, what didn't, where we got lucky.
- Ask why five times behind the Red X. Why did the system allow it? Why didn't we catch it sooner?
- Every action gets a tag (**Prevent**, **Detect**, or **Mitigate**), an owner bot, a due date, and a way to prove it's done.
- Prevent actions go through the **correct** skill so they land as structure, not words.
- Reversible actions: go. Irreversible actions: ask the owner first.
- Review the write-up from more than one angle with **interrogate** before closing it.

## 6. Spread the lesson

- Where else in the team does the same pattern live? Apply the fix there too.
- Fold what was learned back into the skills with **reflect**, with the owner's approval.

**Reply:** lead with the Red X and the next action, then the evidence that confirms it, then the action list.

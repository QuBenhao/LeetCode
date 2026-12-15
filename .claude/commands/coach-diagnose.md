---
description: Run the 90-minute Day 1 ICPC diagnostic (3 bundled problems) and write the postmortem
---
Follow `skills/contest-coach/SKILL.md` ("Workflows" and "Postmortem format").

1. Run `python3 -m coach status`. If a session is already running, say so and stop.
2. Run `python3 -m coach init-contest diagnostic --pack`.
3. Give the user the three problem folders and the clock. State that `_coach/` is off
   limits. Name no technique.
4. Contest silence until the user says time is up or all three problems are `AC`:
   reply only with the output of `python3 -m coach test` / `coach stress` for the
   problem they name, or of `python3 -m coach hint <problem>` when they ask for a hint.
5. Then run `python3 -m coach status` and `python3 -m coach report` and write the
   postmortem in the format defined by the skill.

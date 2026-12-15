---
description: Write an ICPC postmortem for the current or last session from the ledger
---
Follow `skills/contest-coach/SKILL.md` ("Postmortem format").

1. Run `python3 -m coach status` and `python3 -m coach report`.
2. Read `_coach/meta.json` of each attempted problem; its `spoiler` field and
   `hints.json` let you discuss the intended technique now that the session is over.
3. Write the postmortem: score line, per-problem verdict timeline with first-AC latency,
   dirt and trap tags, pacing against the time budget, one habit to change, and the
   next drill command from the report. Every number must come from the CLI output.
4. Do not restart the clock or delete ledger entries.

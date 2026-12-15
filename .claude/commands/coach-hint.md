---
description: Give the next minimal-spoiler hint tier for a problem (logged as dirt)
argument-hint: <problem id>
---
Follow `skills/contest-coach/SKILL.md` (rule 5).

1. Run `python3 -m coach status` to find the active session and the problem id.
2. Run `python3 -m coach hint <problem>`. It serves the next tier only: an invariant
   question, then a structure keyword, then a minimal diff. Tiers cannot be skipped;
   each call moves to the next tier, and after tier 3 the CLI says the tiers are
   exhausted (`--tier N` replays a tier that was already served).
   Tier 1 is free; tiers 2 and 3 each add `+5 min` of dirt when first served. A replay
   and any hint after the problem is `AC` are free (the CLI prints no dirt line then).
3. Reply with exactly the hint text the CLI printed and the dirt it recorded.
   Add nothing: no explanation, no second hint, no reaction to the user's code.

---
description: Run a timed ICPC mock contest with newly authored problems, then a postmortem
argument-hint: [number of problems] [minutes] [comma-separated topic buckets]
---
Follow `skills/contest-coach/SKILL.md`.

1. Run `python3 -m coach status`. If a timed session is already running, say so and stop.
2. Decide the shape with the user if the arguments are missing (default: 3 problems,
   90 minutes). Run
   `python3 -m coach init-contest mock-<YYYYMMDD> --problems N --minutes M --topics a,b,c`
   with topic buckets from `coach/topics.py`, or omit `--topics` to choose them yourself.
3. For every problem folder follow "Handing over an authored problem" in the skill:
   write the statement, samples, `_coach/*`, verify it with `python3 -m coach verify`,
   and make sure the folder name and statement leak no technique.
4. Run `python3 -m coach start` (authoring time is not on the clock; the session
   waits for this command). Give the user the problem folders and the clock. Then
   observe contest silence.
5. When time is up or everything is `AC`, run `python3 -m coach status` and
   `python3 -m coach report` and write the postmortem in the skill's format.

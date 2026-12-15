---
description: Start a single timed ICPC drill (recommended, bundled, or by topic) and judge it
argument-hint: [pack id or topic, optional]
---
Follow `skills/contest-coach/SKILL.md`.

1. Run `python3 -m coach status`. If a timed session is already running, do not start
   another one; judge the current one instead.
2. Pick the drill:
   - no argument: `python3 -m coach drill`
   - a bundled id such as `diag_b`: `python3 -m coach drill --pack diag_b`
   - a topic: `python3 -m coach drill --topic <bucket>`; then author the problem per
     the skill's "Handing over an authored problem" section, and never print the topic.
     Its clock waits for `python3 -m coach start`; run it when you hand the problem over.
3. Give the user the problem folder and the clock, and stop.
4. Judge every submission with `python3 -m coach test` and `python3 -m coach stress`,
   replying with the CLI output only. Serve hints only through `coach hint`.
5. When the problem is `AC` (or the user gives up), run `python3 -m coach report` and
   write a short postmortem.

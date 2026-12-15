# Repository Guidelines

## Project Structure
Problem folders: `problems/problems_<id>/` with `problem.md`, `problem_zh.md`, `solution.*`, `Solution.*`, `solution.md`, testcases. Shared helpers: `python/`, `golang/`, `typescript/`, `cpp/`, `rust/`. Algorithm notes: `algorithm_templates/`. Metadata: `data/`. Tests: `tests/`. Multithreading: `multi_threading/<id>/`. ICPC contest coach: `coach/` (stdlib judge CLI, `python3 -m coach`) and `skills/contest-coach/SKILL.md` (coach protocol).

## Documentation Languages
Use English for engineering documentation and agent instructions by default.
`README_CN.md` and `problem_zh.md` are intentional Chinese editions; maintain
them in Chinese. `algorithm_templates/**/*_zh.md` are the Chinese editions of
the algorithm notes (restored from before the 2026-10-06 translation commit);
keep each in sync content-wise with its English counterpart and maintain it
in Chinese. Preserve quoted source material, localized examples, test data,
and exact filenames when updating nearby English documentation.

## Daily Problem
Identify the daily problem by the dated commit, not by local files:
`git fetch` then look for today's `test: [YYYYMMDD] Add (<id>)` on the default
branch. `daily-problems.json` and `get_daily_path.py` only reflect the last
sync; if the local repo is behind master, their `daily` field is stale and
points to an earlier day's problem.

## Build & Test
- `make verify`: stable local checks (Python codegen/unit, TypeScript smoke, Go helpers)
- `make health`: scan for missing docs/testcases/links/solutions, Rust workspace drift
- `make test` / `make test-unit` / `make test-go-libs`: focused test suites
- `make test-integration` / `make test-codegen` / `make test-coverage` / `npm test`: optional or shared-tooling-only suites (not needed for single-problem solutions)
- `python python/scripts/leetcode.py`: interactive LeetCode helper (fetch/submit)
- `make test-coach`: ICPC coach judge tests (stdlib `unittest`, offline)
- `make help`: full command list

## Solution Style
- Python: concise, trick-oriented, avoid boilerplate
- Prefer math/insight over brute force
- One clean approach per solution file, not multiple explorations

## Commit
Use short prefixes: `test:`, `fix:`, `feat:`. Keep scoped to one change.

## Done Means
- Solution passes test cases (local runner or LeetCode submit)
- No leftover debug prints or commented-out code
- If tooling changed: `make verify` passes
- Changed files summarized

## Security
Do not commit `.env`, LeetCode cookies, PushDeer keys. Required env vars: `COOKIE`, `PROBLEM_FOLDER`, `LANGUAGES`, `LEETCODE_USER`, `PYTHONPATH=.`.

Use `agent-preferences.json` for non-secret language and folder preferences.
Never read `.env`, its copies, browser cookies, or credential stores for those
values. Keep credentials out of agent instructions, terminal output, and test
fixtures. Authenticated fetch/submission and cookie refresh belong in the
owner's separate terminal, without sending credential output to an agent.

Start Claude Code at the repository root so `.claude/settings.json` loads.
It denies `.env` reads and edits, including nested copies, and requires shell
sandboxing without unsandboxed retries. The settings are intended for current
Claude Code on macOS or Linux/WSL2; unsupported sandbox environments fail closed.
`claude doctor` checks configuration errors, and `/status` and `/sandbox` show
the loaded configuration. Do not override these protections for a failing tool.
Git ignores are not access controls, and these Claude settings do not configure
other agents. Review their filesystem permissions separately.

## ICPC Contest Coach (Harness-Agnostic)
The coach protocol lives in `skills/contest-coach/SKILL.md` and applies to every
coding agent (Claude Code, Codex, Cursor, Antigravity, Forge, ...). Claude Code
also exposes it as `/coach-diagnose`, `/coach-drill`, `/coach-mock`, `/coach-hint`
and `/coach-postmortem` (`.claude/commands/`); other harnesses follow the
"Workflows" table in the skill. The judge is `python3 -m coach`: Python 3
standard library only, no network, no API keys. It is offline tooling and never
needs `COOKIE`, `LEETCODE_USER` or any other credential.

When the user asks for a contest, drill, hint, local ACM judging or a contest
review:
- Run `python3 -m coach status` first; it reads the append-only ledger
  `coach/state.json` (clock, solved problems, penalty dirt).
- Author original ICPC-style problems only: `statement.md`, strict `stdin`/`stdout`
  format, constraints, samples, plus hidden `_coach/gen.py`, `_coach/oracle.py`,
  `_coach/sol.py`, `_coach/hints.json`, `_coach/meta.json`; validate with
  `python3 -m coach verify --problem <folder>` before handing it over.
- Sessions with coach-authored problems hold their clock until
  `python3 -m coach start`; run it at the first handover.
- A problem is solved only when `coach stress` passes; a passing `coach test` is a
  sample pass.
- Show no topic tags: the intended technique stays in `_coach/meta.json` until the
  problem is accepted.
- During a timed session reply with the judge's verdict lines only. Hints go
  through `python3 -m coach hint <problem>` (invariant question -> structure
  keyword -> minimal diff, one tier per request). Tier 1 is free; a first-served
  tier 2 or tier 3 hint adds `+5 min` of dirt each. Replays (`--tier N`) and hints
  after a problem is accepted are free.
- Postmortems report the ledger's numbers: `+20 min` per failed submission, `+5 min`
  per paid hint tier,
  first-AC latency, dirt, trap tags, pacing, and the next drill from
  `python3 -m coach report`.
- `coach/state.json` and `coach/workspace/` are personal data and stay
  uncommitted.

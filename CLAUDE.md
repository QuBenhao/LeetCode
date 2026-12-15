# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Local Configuration

This repository supports a local configuration file for personalized settings:

- **`CLAUDE.local.md`** - User-specific configuration (gitignored, won't affect other users)
- Create this file to customize behavior without modifying shared config

Example `CLAUDE.local.md`:
```markdown
## Daily Problem Strategy

- If `solution.py` exists → use Go (`solution.go`)
- Otherwise → use the first language in `agent-preferences.json`
```

Claude Code automatically reads `CLAUDE.local.md` if it exists. Keep it free of
credentials: Git exclusion does not prevent agent reads.

Use `agent-preferences.json` for non-secret language and folder preferences.
Never read `.env` or its copies to discover these values; they can contain login
cookies. See the Security section in `AGENTS.md` for the enforced access boundary.

## Repository Overview

This is a LeetCode solutions repository with multi-language support. Each problem has a dedicated folder with solutions in Python, Go, Java, C++, TypeScript, and Rust.

## Usage Modes

### Primary Mode: Algorithm Practice (Daily)

The main workflow is solving the daily LeetCode problem. In this mode:

- Act as an **algorithm mentor** - provide guidance, suggestions, and optimization strategies
- Discuss algorithmic improvements, trade-offs between approaches
- Share language-specific idioms and optimizations (e.g., Python's `bisect`, Go's `slices`, C++'s `std::lower_bound`)
- Review solutions for correctness, efficiency, and code quality
- **Primary language**: Read `languages` in `agent-preferences.json`. The first entry is primary; an explicit user request takes precedence. This file is for agent preferences, not authentication or CLI environment loading.
- **Use modern syntax**: Use the latest language features (Python 3.12+, Go 1.21+, C++23, etc.) when applicable
- This mode typically runs at least once daily

### Secondary Mode: Architecture & Development (Local Only)

When iterating on project infrastructure, build systems, or architecture:

- Act as a **software architect/engineer**
- Changes should remain **local only** - not pushed to remote
- Only the repository owner modifies architecture; other users just consume the project
- Focus on: build tooling, test infrastructure, new language support, CI/CD

**Note:** The `.claude/` memory files (`memory/`) are for local AI context only and should NOT be pushed to remote - they help AI understand project context but aren't part of the codebase.

## Project Structure

- `problems/problems_N/` - Solution folder for LeetCode problem N
  - `solution.py` - Python solution
  - `testcase.py` - Test cases (Python class format)
  - `testcase` - Test cases (JSON format: `[inputs_str, outputs]`)
  - `solution.go`, `Solution.java`, `Solution.cpp`, `solution.rs`, `solution.ts` - Other language implementations
  - `link.json` - Link to another problem with identical solution (see Problem Linking section)
- `python/` - Base classes (`Solution`, `Testcase`) and CLI tools
- `algorithm_templates/` - Algorithm templates (binary search, sliding window, DP, graph algorithms, etc.)

## Development Commands

### Environment Setup

The owner configures `.env` in a separate terminal. Agents use
`agent-preferences.json` and must not open or modify `.env`. Non-secret CLI
settings include:
```env
PYTHONPATH=.
PROBLEM_FOLDER="problems"
AUTO_LINK_SIMILAR="false"  # Set to "true" to enable auto-linking similar problems
```

Without `PYTHONPATH=.`, Python imports will fail with `ModuleNotFoundError: No module named 'python'`.

### Install Dependencies
```bash
pip install -r python/requirements.txt
```

### Run Tests
```bash
# Single problem test (reads "daily" field from daily-{folder}.json)
PYTHONPATH=. python python/test.py

# Multiple problems test (reads "plans" field from daily-{folder}.json)
PYTHONPATH=. python python/tests.py
```

The JSON config file is `daily-{folder}.json` at repository root. Agents use
`problem_folder` in `agent-preferences.json` (normally `problems` →
`daily-problems.json`); the owner keeps the CLI's `PROBLEM_FOLDER` consistent.

Example config:
```json
{
    "daily": "2751",
    "plans": ["3833", "problems", "3834", "problems"]
}
```
The `plans` array alternates between problem IDs and folder names.

### Main CLI Tool (fetch problems, submit solutions)
```bash
PYTHONPATH=. python python/scripts/leetcode.py
```

Interactive menu with options: Get Problem, Submit, Change Test, Contest, Clean, Favorites.

### Utility Scripts

All scripts require `PYTHONPATH=.` and read config from `.env` / `daily-{folder}.json`.
Scripts that need the private `.env`, including authenticated fetch, submission,
and cookie updates, are owner-run operations outside the agent session. Do not
disable the sandbox, expose a cookie in an argument, or copy `.env` elsewhere to
make a blocked command work.

| Script | Purpose | Key Args |
|--------|---------|----------|
| `get_problem.py` | Fetch problem by ID/slug | `-id PROBLEM_ID`, `-slug SLUG`, `-f` (force overwrite) |
| `daily_auto.py` | Auto-generate daily problem + study plans | No args |
| `submit.py` | Submit solution to LeetCode | `LANG -id=ID` (LANG required: py/go/java/cpp/ts/rs) |
| `daily_submission.py` | Fetch accepted submissions from LeetCode | No args |
| `tools.py` | Backfill ratings, random/remain problems | `rating`, `lucky`, `remain` subcommands |
| `leetcode_cookie_updater.py` | Auto-update Cookie from browser | `--repo REPO`, `--env PATH` |
| `spider.py` | Extract holidays/problems from HTML | `holiday`, `problems` subcommands |
| `ranking_crawler.py` | Crawl LeetCode ranking stats | No args |
| `batch_link_lcr.py` | Batch link LCR problems to main site | No args |

## Solution Template

```python
import solution
from typing import *

class Solution(solution.Solution):
    def solve(self, test_input=None):
        return self.methodName(*test_input)

    def methodName(self, ...) -> ReturnType:
        # Implementation
        pass
```

## Testcase Template

```python
from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])

class Testcase(testcase.Testcase):
    def __init__(self):
        self.testcases = []
        self.testcases.append(case(Input=[...], Output=[...]))

    def get_testcases(self):
        return self.testcases
```

## Multi-Language Test Commands

All languages read from `daily-{folder}.json` config file **except Rust** (see notes below).

| Language | Single Problem                                                                                           | Multiple Problems                                                                                                 |
|----------|----------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| Python | `PYTHONPATH=. python python/test.py`                                                                     | `PYTHONPATH=. python python/tests.py`                                                                             |
| Go | `go test -tags=goexperiment.jsonv2 golang/solution_test.go golang/test_basic.go -test.timeout 3s`        | `go test -tags=goexperiment.jsonv2 golang/problems_test.go golang/test_basic.go -test.timeout 10s`                |
| Java | `mvn test -Dtest="qubhjava.test.TestMain"`                                                               | `mvn test -Dtest="qubhjava.test.ProblemsTest"`                                                                    |
| TypeScript | `npm test --alwaysStrict --strictBindCallApply --strictFunctionTypes --target ES2022 typescript/test.ts` | `npm test --alwaysStrict --strictBindCallApply --strictFunctionTypes --target ES2022 typescript/problems.test.ts` |
| C++ | `bazel test //:daily_test --cxxopt=-std=c++23 --cxxopt=-O2 --test_output=all` | `bazel test $(bazel query 'filter("plan_*", kind(cc_test, //...))') --cxxopt=-std=c++23 --test_output=all` |
| Rust | `cargo test --test solution_test`                                                                        | `cargo test --test solutions_test`                                                                                |

### Language-Specific Notes

**Go:**
- Requires `-tags=goexperiment.jsonv2` for `encoding/json/v2` (Go 1.25+)
- Run `PYTHONPATH=. python golang/go_setup.py` to generate `solution_test.go` and `problems_test.go` from `daily-{folder}.json`
- Must use specific file paths (not package path) to avoid compiling all test files:
  ```bash
  # Single problem - only compiles solution_test.go
  go test -tags=goexperiment.jsonv2 golang/solution_test.go golang/test_basic.go -test.timeout 3s
  # Multiple problems - only compiles problems_test.go
  go test -tags=goexperiment.jsonv2 golang/problems_test.go golang/test_basic.go -test.timeout 10s
  ```

**Rust:**
- Test configuration requires dynamic setup (like Java):
  1. Run `PYTHONPATH=. python rust/cargo_setup.py` to generate minimal `Cargo.toml`
  2. Run `cargo test --test solution_test`
  3. Restore with `cp Cargo.toml.full Cargo.toml` when done
- The script reads `daily-{folder}.json` and only compiles configured problems

**TypeScript:**
- Requires `npm install` first to get `jest`

**C++:**
- Optional AddressSanitizer for memory debugging: add `--cxxopt=-fsanitize=address --linkopt=-fsanitize=address` to bazel commands

**Environment Dependencies:**
- Java: Maven (`mvn`)
- TypeScript: Node.js + npm
- C++: Bazel
- Rust: Cargo

## Architecture Notes

- Base classes `Solution` and `Testcase` in `python/solution.py` and `python/testcase.py` define abstract `solve()` and `get_testcases()` methods
- Test runner dynamically imports `solution.py` and `testcase.py` from problem folders using `importlib`
- Language writers in `python/lc_libs/` handle multi-language solution generation and submission

## Problem Linking

When two problems have identical or nearly identical solutions (e.g., same problem with different constraints), use the link feature to avoid duplicate code:

```bash
# Create a link from problem 3741 to problem 3740
PYTHONPATH=. python python/scripts/link_problem.py -t 3741 -s 3740 -r "Same problem, different constraints (n <= 10^5 vs n <= 100)"

# Create link and delete existing solution files (including Cargo.toml)
PYTHONPATH=. python python/scripts/link_problem.py -t 3741 -s 3740 -r "reason" -d
```

This creates a `link.json` file in the target problem folder:
```json
{
  "link_to": "3740",
  "link_folder": "problems",
  "reason": "Same problem, different constraints (n <= 10^5 vs n <= 100)"
}
```

The test framework automatically resolves links and uses the linked solution.

### Auto-Link Similar Problems

Auto-linking is controlled by the `AUTO_LINK_SIMILAR` environment variable:

| Setting | Behavior |
|---------|----------|
| `AUTO_LINK_SIMILAR=false` (default) | No auto-linking |
| `AUTO_LINK_SIMILAR=true` | Auto-detect and link similar problems |

When enabled, the system compares:
- Problem descriptions (normalized, ignoring constraints)
- Method signatures (method name, parameters, return type)
- Title similarity (ignoring version numbers like I, II, III)

If a similar problem is found (≥70% similarity), only `link.json` is created instead of solution files.

For GitHub Actions, set `AUTO_LINK_SIMILAR` secret to `true` in repository settings.

## ICPC Contest Coach

An offline contest coach pairs this agent with a local ACM judge (`python3 -m coach`,
Python 3 standard library only). The protocol is harness-agnostic and documented in
`skills/contest-coach/SKILL.md` and the "ICPC Contest Coach" section of `AGENTS.md`;
the same rules apply here. Slash commands: `/coach-diagnose` (90-minute Day 1
diagnostic on the three bundled problems), `/coach-drill`, `/coach-mock`, `/coach-hint`,
`/coach-postmortem`.

- Start every coach task with `python3 -m coach status` (reads `coach/state.json`).
- Run `make test-coach` after changing anything under `coach/`.
- The coach needs no credentials and must not read `.env`.

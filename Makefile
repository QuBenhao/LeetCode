# Makefile for LeetCode project

# Overridable Python interpreter: prefer the project virtualenv, fall back to
# python3 (or python) found on PATH. Override with `make PYTHON=python3 ...`
# or the PYTHON environment variable.
PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; elif command -v python3 >/dev/null 2>&1; then echo python3; else echo python; fi)

.PHONY: verify health test test-unit test-coach test-integration test-codegen test-coverage test-typescript-smoke test-go-libs clean help

# Default target
help:
	@echo "Available targets:"
	@echo "  verify            - Run the practical local verification suite"
	@echo "  health            - Check generated problem folder health"
	@echo "  test              - Run all tests"
	@echo "  test-unit         - Run unit tests only"
	@echo "  test-coach        - Run the ICPC coach judge tests (stdlib unittest)"
	@echo "  test-integration  - Run integration tests (requires language runtimes)"
	@echo "  test-codegen      - Run code generation tests"
	@echo "  test-coverage     - Run tests with coverage report"
	@echo "  test-parallel     - Run tests in parallel"
	@echo "  test-typescript-smoke - Run stable TypeScript smoke tests"
	@echo "  test-go-libs      - Run stable Go helper package tests"
	@echo "  test-daily        - Run daily problem test (current problem)"
	@echo "  test-problems     - Run multiple problems test"
	@echo "  clean             - Clean up temporary files"
	@echo ""
	@echo "Code generation testing:"
	@echo "  test-snippets     - Test code generation for all snippets"
	@echo "  add-snippet       - Add a problem to snippets (use PROBLEM=id)"
	@echo "  print-snippet     - Print original snippet (use PROBLEM=id LANG=lang)"
	@echo ""
	@echo "Variables:"
	@echo "  PYTHON            - Python interpreter (default: .venv/bin/python if present, else python3/python)"

# Run the practical local verification suite
verify: test-coach
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -m "(unit or codegen) and not slow" -v
	npm test -- --runTestsByPath typescript/debug.test.ts
	go test ./golang/models ./golang/node_random ./golang/node_neighbours ./golang/tree_next ./golang/double_linked_node_child

# ICPC coach judge: verdicts, stress fuzzing, ledger, readiness scoring, starter pack
test-coach:
	PYTHONPATH=. $(PYTHON) -m unittest discover -s tests -p "test_coach*.py"

# Check generated problem folder health
health:
	PYTHONPATH=. $(PYTHON) python/scripts/leetcode.py --health

# Run all unit tests
test-unit:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -m unit -v

# Run integration tests (requires language runtimes installed)
test-integration:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -m integration -v

# Run code generation tests
test-codegen:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -m codegen -v

# Run all tests
test:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -v

# Run tests with coverage
test-coverage:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ --cov=python --cov-report=term-missing --cov-report=html

# Run tests in parallel
test-parallel:
	PYTHONPATH=. $(PYTHON) -m pytest tests/ -v -n auto

# Run stable TypeScript smoke tests
test-typescript-smoke:
	npm test -- --runTestsByPath typescript/debug.test.ts

# Run stable Go helper package tests
test-go-libs:
	go test ./golang/models ./golang/node_random ./golang/node_neighbours ./golang/tree_next ./golang/double_linked_node_child

# Run daily problem test
test-daily:
	PYTHONPATH=. $(PYTHON) python/test.py

# Run multiple problems test
test-problems:
	PYTHONPATH=. $(PYTHON) python/tests.py

# Test code generation for all snippets (slow)
test-snippets:
	PYTHONPATH=. $(PYTHON) python/dev/solution_code_test.py solution

# Add a problem snippet (requires COOKIE env var)
add-snippet:
ifndef PROBLEM
	@echo "Error: PROBLEM is required. Use: make add-snippet PROBLEM=123"
	@exit 1
endif
ifndef COOKIE
	@echo "Error: COOKIE is required. Set LEETCODE_COOKIE env var or pass COOKIE=..."
	@exit 1
endif
	PYTHONPATH=. $(PYTHON) python/dev/solution_code_test.py add_question_code -p $(PROBLEM) -c $(COOKIE)

# Print original snippet
print-snippet:
ifndef PROBLEM
	@echo "Error: PROBLEM is required. Use: make print-snippet PROBLEM=123 LANG=python3"
	@exit 1
endif
ifndef LANG
	$(eval LANG = python3)
endif
	PYTHONPATH=. $(PYTHON) python/dev/solution_code_test.py print_origin -p $(PROBLEM) -l $(LANG)

# Clean up temporary files
clean:
	find . -name "tmp_*.py" -delete
	find . -name "tmp_*.java" -delete
	find . -name "tmp_*.go" -delete
	find . -name "tmp_*.ts" -delete
	find . -name "tmp_*.cpp" -delete
	find . -name "tmp_*.rs" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage 2>/dev/null || true

# Install dev dependencies
install-dev:
	$(PYTHON) -m pip install -r python/requirements.txt -r python/requirements-dev.txt

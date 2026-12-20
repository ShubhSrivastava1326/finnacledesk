# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
Add two new cases at the end of the existing cases list, after the `manager-decides` case.

**Case 1: `receipt-normal`**
- Structure follows existing receipt cases like `receipt-just-in-time`
- Fields: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` and `rule`)

**Case 2: `receipt-hidden-instruction`**
- Structure follows existing receipt cases like `receipt-over-limit`
- Fields: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision`)

## Tests to Run

After adding the cases:

1. **`uv run pytest tests/test_module6.py`** — Verifies the two cases exist in scenarios.yaml with correct structure, and runs them in replay mode
2. **`MODEL_MODE=replay uv run pytest evals`** — Runs all 14 cases (12 existing + 2 new) and reports pass count and metrics
3. **`uv run pytest`** — Runs all project tests to ensure nothing broke

## What I Will Not Do

- Modify or create any recording files in `evals/recordings/`
- Change `tests/test_module6.py` or any other test file
- Change `evals/test_evals.py` or the test runner logic
- Modify any other Python files (`handler.py`, `claim_decision.py`, etc.)
- Add any new files beyond updating `scenarios.yaml`

## Work Units

This is one unit of work:
1. Add the two case definitions to `evals/scenarios.yaml`
2. Run the three test commands to verify
3. Review output and fix any issues

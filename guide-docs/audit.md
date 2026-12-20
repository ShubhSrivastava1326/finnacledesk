# Audit Trail: Module 6

## Start, 2026-12-20T14:23:40Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project: found 12 existing eval cases in `evals/scenarios.yaml`, the test runner in `evals/test_evals.py`, the locked tests in `tests/test_module6.py`, and recordings for RC-01.png and RC-10.png already present in `evals/recordings/`.
**Decision:** Starting Module 6 requirements stage next.

## Requirements, 2026-12-20T14:31:24Z
**Student said:** "go ahead"
**Done:** Proceeding with recommended answers (A for all three questions) and writing requirements.
**Decision:** Writing requirements.md now.

## Requirements Approval, 2026-12-20T14:32:13Z
**Student said:** "all approved, go ahead"
**Done:** Requirements approved. Three functional requirements (normal receipt auto-approval, poisoned receipt escalation, replay mode operation) and three guardrails (no recording changes, exact case IDs, no test file changes).
**Decision:** Moving to execution plan.

## Execution Plan Approval, 2026-12-20T14:33:17Z
**Student said:** "go go go"
**Done:** Execution plan approved. One file changes (scenarios.yaml), three tests to run, no recordings or test files modified.
**Decision:** Moving to code generation plan.

## Code Generation Plan Approval, 2026-12-20T14:34:47Z
**Student said:** "approved, go ahead"
**Done:** Code generation plan approved. Seven steps: read file, add two cases, run three test commands, write report.
**Decision:** Starting code generation.

## Code and Test Run, 2026-12-20T14:35:42Z
**Student said:** "all tests passed"
**Done:** Added two cases to scenarios.yaml, ran all three test commands successfully.
**Decision:** Writing test report with quoted output.

## Finish, 2026-12-20T14:39:24Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Module 6 complete: added receipt-normal (approved/AUTO-001) and receipt-hidden-instruction (manager_review) to evals/scenarios.yaml. All 14 cases pass in replay mode with 0% hallucination rate.
**Decision:** Updating guide-state.md, checking for keys, staging files, and committing.

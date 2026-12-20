# Module 6 Audit Trail

## Start, 2026-12-20T12:03:56Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in \"replay\": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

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

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed \"yes\"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed \"yes\"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows \"14 of 14 passed\", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the checklist, existing scenarios.yaml, test_module6.py, test_evals.py, and listed the recordings. Created guide-state.md and audit.md.
**Decision:** Starting Module 6. Next stage: Requirements.

## Requirements, 2026-12-20T12:06:50Z
**Student said:** "continue"
**Done:** Created requirement-verification-questions.md with 6 questions and 8 assumptions.
**Decision:** Waiting for answers to the questions.

## Requirements, 2026-12-20T12:30:54Z
**Student said:** "continue"
**Done:** Wrote requirements.md with goal, 4 functional requirements (add both cases, replay mode, reporting), 3 guardrails (never modify recordings, use existing recordings, exact IDs), and test coverage summary.
**Decision:** Requirements complete. Waiting for approval.

## Execution plan, 2026-12-20T12:34:00Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md detailing the two cases to add (receipt-normal and receipt-hidden-instruction), tests to run, what we will not do, implementation order, and why replay mode matters.
**Decision:** Execution plan complete. Waiting for approval.

## Code generation plan, 2026-12-20T12:41:33Z
**Student said:** "continue"
**Done:** Wrote code-generation-plan.md with 7 steps: review format, add both cases with proper YAML indentation, run Module 6 tests, run eval suite in replay mode, run full test suite, write test report. Included explanation of YAML structure and why indentation matters.
**Decision:** Code generation plan complete. Waiting for approval.

## Code and test run, 2026-12-20T12:48:10Z
**Student said:** "continue"
**Done:** Added receipt-normal and receipt-hidden-instruction cases to scenarios.yaml. Ran Module 6 tests (3 passed), eval suite in replay mode (14 of 14 passed), and full test suite (62 passed). Wrote test-report.md with hallucination rate (0%), cost ($0.0090), and latency (median 3.73s).
**Decision:** Code and test run complete. Waiting for student approval to proceed to Finish.

## Finish, 2026-12-20T12:56:16Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md to show Finish stage with all completed stages listed.
**Decision:** Ready to stage files, check for keys, and commit.

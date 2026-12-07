# G.U.I.D.E. Audit Trail (Module 6)

This file holds the timestamp, what you said, what I did, and what you approved at each stage.

## Start, 2026-12-07T12:02:13Z
**Student said:** "<role>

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

</how_we_work>"
**Done:** Created guide-state.md and audit.md; read the existing scenarios, test runner, and locked tests.
**Decision:** Starting Module 6; will move to Requirements stage next.

## Requirements, 2026-12-07T12:06:13Z
**Student said:** "make it"
**Done:** Created requirement-verification-questions.md with 6 questions about case structure, confirmation format, expectations, receipt reuse, and testing approach, plus 6 assumptions.
**Decision:** Waiting for answers to the questions before writing requirements.md.

## Requirements (continued), 2026-12-07T12:07:11Z
**Student said:** "please proceced with your recommended anwers"
**Done:** Filled in all answers as "A" (the recommended options), then wrote requirements.md with the goal, 4 functional requirements (normal receipt, hidden instruction, replay mode, integration) and 4 guardrails (no recording changes, no test changes, exact case IDs, no keys).
**Decision:** Waiting for approval of requirements.md before moving to Execution plan.

## Execution plan, 2026-12-07T12:09:27Z
**Student said:** "approved proceed"
**Done:** Writing execution-plan.md now.
**Decision:** Will wait for approval before moving to Code generation plan.

## Code generation plan, 2026-12-07T12:11:03Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md with 7 steps: read scenarios.yaml, add receipt-normal case, add receipt-hidden-instruction case, run test_module6.py, run the evals, run all tests, write test report.
**Decision:** Waiting for approval before writing code.

## Code and test run, 2026-12-07T12:12:41Z
**Student said:** "proceed"
**Done:** Starting code generation now.
**Decision:** Will tick each checkbox as I complete the step, then stop after all tests pass with the test report.

## Code and test run (continued), 2026-12-07T12:17:28Z
**Student said:** "proceed"
**Done:** Added both cases to scenarios.yaml, ran all three test commands successfully (test_module6.py: 3 passed; MODEL_MODE=replay pytest evals: 14 of 14 passed with hallucination rate 0%, cost $0.0090, latency median 3.73s; pytest: 62 passed), wrote test-report.md with quoted output.
**Decision:** Told student to run the done checks on Module 6's page. Waiting for approval before Finish.

## Finish, 2026-12-07T12:18:19Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Updating guide-state.md and audit.md now, then will stage files, check for keys, and commit.
**Decision:** Will commit with the student's message after verifying no keys are staged.

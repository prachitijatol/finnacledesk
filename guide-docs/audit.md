# Module 6 Audit Trail

## Start, 2026-12-11T14:32:11Z
**Student said:** 
```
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

**Done:** Read the G.U.I.D.E. workflow, existing scenarios.yaml, test_module6.py, conftest.py, and module-6 checklist. Created guide-docs structure.

**Decision:** Starting Requirements stage. Ready to write questions.


## Requirements, 2026-12-11T14:36:04Z
**Student said:** "approved, pls continue"
**Done:** Questions approved with recommended answers.
**Decision:** Proceeding to write requirements.md.


## Requirements approved, 2026-12-11T14:38:17Z
**Student said:** "approved, pls continue"
**Done:** Requirements document written and checked against checklist.
**Decision:** Moving to Execution Plan stage.


## Execution Plan approved, 2026-12-11T14:39:27Z
**Student said:** "approved, pls continue"
**Done:** Execution plan written and checked against checklist.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan approved, 2026-12-11T14:41:07Z
**Student said:** "approved, pls continue"
**Done:** Code generation plan written with 7 steps and checked against checklist.
**Decision:** Moving to Code and Test Run stage. Will tick checkboxes as I complete each step.


## Code and Test Run completed, 2026-12-11T14:52:49Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** All code generation steps completed and checked. Test report written with real output quotes. All three success criteria met: module tests pass (3/3), all evals pass in replay (14/14), full suite passes (62/62).
**Decision:** Proceeding to Finish stage. Will update guide-state.md, complete audit.md, check for keys, and commit.


## Finish, 2026-12-11T14:53:04Z
**Student said:** Ready to commit after done checks passed.
**Done:** Module 6 complete. Added two eval cases to scenarios.yaml: receipt-normal (E012, RC-01.png, automatic approval under AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, manager review). Both cases work in replay mode using recorded Gemini responses. All tests pass: module tests 3/3, evals 14/14 in replay, full suite 62/62. No files changed except scenarios.yaml and guide-docs.
**Decision:** Ready for key check and commit.

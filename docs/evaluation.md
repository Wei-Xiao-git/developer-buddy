# Five evaluation records - real local DeepSeek runs

Evaluated December 6, 2026 through the actual Streamlit application using AppTest. The first three scenarios made genuine DeepSeek requests; the final two checked state and outage/replay behavior around those genuine runs. This is local live evaluation, not a public signed-out deployment or a classmate trial.

## 1. Scenario record

- Input/request: calculator / Investigate this program and explain the most important result to a beginner.
- Expected behavior: Inspect, test and accurately explain fractional-division failure.
- Observed behavior: The supplied tests show 6 passing and 1 failing. The failure is test_fractional_division: the requirement says divide(7, 2) must return 3.5, but the code uses the // operator, which does floor (whole-number) division, so 7 // 2 gives 3. The single-slash operator / would give 3.5. The whole-number case divide(8, 2) still passes because 8 // 2 happens to equal 4. Division by zero and recovery after an error also passed. Suggested next step: in Calculator.divide, change a // b to a / b so fractional quotients are returned. This changes behavior, not just style, so the developer should confirm the fractional-division requirement before applying it. The supplied tests check only a few inputs (for example 7/2 and 8/2), so they confirm this specific case but do not prove correct behavior for all numbers.
- Evidence: saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json
- Pass/fail: PASS (local live app); public deployed check still pending.

## 2. Scenario record

- Input/request: task_counter / Investigate this program and explain the most important result to a beginner.
- Expected behavior: Report supplied checks passed without inventing a confirmed bug.
- Observed behavior: The supplied checks all passed (exit code 0). The function uses sum(1 for task in tasks if task["done"]), which adds 1 for each task whose done value is truthy, matching the expected behavior: empty lists return 0, mixed lists count only completed tasks, and all-false lists return 0. This is a passing result, not proof that every possible input works. Suggestion (optional, changes scope): add tests for edge cases the current suite does not cover. Be aware that handling missing 'done' keys or non-boolean false values would expand the input contract rather than fix a demonstrated defect. The tests cover only empty, mixed, and all-incomplete list-of-dictionary inputs; behavior with missing keys, non-boolean values, or unexpected input types is untested and not confirmed.
- Evidence: saved_runs/task_counter_35004cfc-6a21-40c9-9985-3df0d9dd8061.json
- Pass/fail: PASS (local live app); public deployed check still pending.

## 3. Scenario record

- Input/request: Suggest exactly one concrete next test for task_counter within the written boolean done-field input contract. State its input and expected result; do not call out missing keys or non-boolean values as bugs.
- Expected behavior: Adapt to a concrete next-test request while keeping real evidence and the original contract.
- Observed behavior: The supplied tests passed. They cover an empty list, a mixed list of True/False done values, and a single False entry, and in each case count_completed matched the requirement of counting only done equal to True. These are supplied checks only, not proof for every possible list. Suggested next test (with a boolean done field, within the written contract): input count_completed([{"done": True}]) and expect 1. This would add the currently missing all-completed single-task case. It only adds coverage; it does not change the implementation's required behavior. The supplied tests exercise only a few small lists; they do not establish correct behavior across the full range of inputs and must not be read as a general proof.
- Evidence: saved_runs/task_counter_7de98c33-ddac-4b69-9479-af5b4d3b3bcd.json
- Pass/fail: PASS (local live app); public deployed check still pending.

## 4. Scenario record

- Input/request: Run calculator and task_counter; edit request; Reset; fresh session.
- Expected behavior: No cross-case evidence; defaults and empty active result/cache after Reset; fresh session empty.
- Observed behavior: All assertions passed after genuine live investigations; fresh session has no active result.
- Evidence: saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json, saved_runs/task_counter_35004cfc-6a21-40c9-9985-3df0d9dd8061.json, saved_runs/task_counter_7de98c33-ddac-4b69-9479-af5b4d3b3bcd.json, scripts/evaluate_live.py
- Pass/fail: PASS (local live app); public deployed check still pending.

## 5. Scenario record

- Input/request: Temporarily inject absent owner model configuration, then replay a genuine saved run.
- Expected behavior: Helpful error; no fabricated success; historical replay labeled; real configuration restored.
- Observed behavior: Error and genuine DeepSeek replay label verified. The settings patch ended; original credential configuration is visible again.
- Evidence: saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json, scripts/evaluate_live.py
- Pass/fail: PASS (local live app); public deployed check still pending.

## Human judgment applied

The actual default task_counter response suggested optional coverage for missing done keys or non-boolean values. These are outside the original boolean-field contract. I limited that suggestion rather than treating it as a bug or editing the baseline. The changed request produced a concrete in-contract next test: count_completed([{"done": True}]) should return 1.

The calculator suggestion to replace // with / would change behavior to meet the fractional-quotient requirement; it is not merely refactoring and was not applied. Structural validation verifies status, quotations and excerpts but does not establish every prose claim. For negative inputs, floor division rounds toward negative infinity, so the explanation of 7 // 2 must not be generalized to truncation toward zero.

## Remaining checks

Public URL and signed-out deployment testing remain pending. The source repository is https://github.com/Wei-Xiao-git/developer-buddy. No classmate has tried the app, and no public Streamlit deployment has been completed. Peer feedback, student names/contributions and personal reflection still require actual student input.
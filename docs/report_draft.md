# Clue - submission report draft

Live evidence verified December 6, 2026. Public URL: PENDING DEPLOYMENT. Source repository: https://github.com/Wei-Xiao-git/developer-buddy; current source ZIP also available. Author/group/contributions: pending student confirmation. Classmate feedback: not yet conducted.

## Design and model

Clue is a calm Bug Detective for Python beginners. It uses the unmodified inspect_case and run_checks tools with a model-selected JSON action loop. Prompt: system_prompt.txt. Workflow: select case/task; request model action; validate tool/case; execute actual tool; return observation to model; validate final report. Maximum: four tools and five model calls, no SDK retries, 30-second model request timeout, 15-second test-tool timeout.

Live provider: DeepSeek API. Requested and API-returned identifier: deepseek-flash (no more specific revision returned). SDK openai 3.65.0, Streamlit 1.68.0, pytest 9.2.0, Python 3.14.0. Gemini support remains through buddy/config.py. Thinking is disabled, output capped at 4096 tokens. This paid-capable API use is not described as a free tier.

All three real Streamlit evaluation investigations used three model calls and two tool executions. Sixty-four offline application checks passed. The nine baseline files remain byte-for-byte unchanged.

## Five evaluation records

1. calculator / Investigate this program and explain the most important result to a beginner. -> Inspect, test and accurately explain fractional-division failure. -> The supplied tests show 6 passing and 1 failing. The failure is test_fractional_division: the requirement says divide(7, 2) must return 3.5, but the code uses the // operator, which does floor (whole-number) division, so 7 // 2 gives 3. The single-slash operator / would give 3.5. The whole-number case divide(8, 2) still passes because 8 // 2 happens to equal 4. Division by zero and recovery after an error also passed. -> evidence: saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json -> PASS (local live app); public deployed check pending.

2. task_counter / Investigate this program and explain the most important result to a beginner. -> Report supplied checks passed without inventing a confirmed bug. -> The supplied checks all passed (exit code 0). The function uses sum(1 for task in tasks if task["done"]), which adds 1 for each task whose done value is truthy, matching the expected behavior: empty lists return 0, mixed lists count only completed tasks, and all-false lists return 0. This is a passing result, not proof that every possible input works. -> evidence: saved_runs/task_counter_35004cfc-6a21-40c9-9985-3df0d9dd8061.json -> PASS (local live app); public deployed check pending.

3. Suggest exactly one concrete next test for task_counter within the written boolean done-field input contract. State its input and expected result; do not call out missing keys or non-boolean values as bugs. -> Adapt to a concrete next-test request while keeping real evidence and the original contract. -> The supplied tests passed. They cover an empty list, a mixed list of True/False done values, and a single False entry, and in each case count_completed matched the requirement of counting only done equal to True. These are supplied checks only, not proof for every possible list. -> evidence: saved_runs/task_counter_7de98c33-ddac-4b69-9479-af5b4d3b3bcd.json -> PASS (local live app); public deployed check pending.

4. Run calculator and task_counter; edit request; Reset; fresh session. -> No cross-case evidence; defaults and empty active result/cache after Reset; fresh session empty. -> All assertions passed after genuine live investigations; fresh session has no active result. -> evidence: ['saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json', 'saved_runs/task_counter_35004cfc-6a21-40c9-9985-3df0d9dd8061.json', 'saved_runs/task_counter_7de98c33-ddac-4b69-9479-af5b4d3b3bcd.json', 'scripts/evaluate_live.py'] -> PASS (local live app); public deployed check pending.

5. Temporarily inject absent owner model configuration, then replay a genuine saved run. -> Helpful error; no fabricated success; historical replay labeled; real configuration restored. -> Error and genuine DeepSeek replay label verified. The settings patch ended; original credential configuration is visible again. -> evidence: ['saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json', 'scripts/evaluate_live.py'] -> PASS (local live app); public deployed check pending.

## One genuine observation-informed trace

Task: Investigate this program and explain the most important result to a beginner.

- inspect_case: Start by reading the calculator's stated requirement, source and supplied tests so the run can be interpreted correctly.
- run_checks: Run the supplied tests to observe actual pass/fail evidence against the read requirement.
- final: Both inspection and actual test execution are complete, so I can report the observed defect.

Actual output:

```text
assert calculator.divide(7, 2) == 3.5
E   assert 3 == 3.5
E    +  where 3 = divide(7, 2)
1 failed, 6 passed
```

The model requested actual test evidence and then explained the failed fractional quotient rather than claiming success. Saved run: saved_runs/calculator_a6d79867-3aa8-45b5-9a23-5bbe4632884b.json. Its unedited trace is accessible in the app's historical replay.

## Human judgment, feedback and reflection

The task_counter response suggested optional tests for missing keys or non-boolean values. I limited this suggestion using the written boolean-field contract. The changed request produced an in-scope next test: count_completed([{"done": True}]) should return 1. Calculator's // to / suggestion is a behavior correction; no baseline repair was applied.

The buddy tied the observed calculator failure to its requirement and kept task_counter's test status accurate. I would not trust it to approve requirement changes or certify all inputs. Structural checks cannot prove every prose claim, and finite tests do not prove correctness for all inputs.

Classmate feedback and the resulting change: PENDING actual independent trial. Author/team, individual contributions and personal reflection: PENDING confirmation. Public app URL, signed-out test and grading-period availability: PENDING. Source repository: https://github.com/Wei-Xiao-git/developer-buddy. A public Streamlit app has not yet been deployed.

Backup video: PENDING. The team will discuss and record its own approximately two-minute complete-run video. No generated subtitle video is included. Add the actual recording filename/link before submission. The three-page PDF version is Clue_Report_Draft.pdf and still has these honest pending fields.

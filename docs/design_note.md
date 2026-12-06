# Clue — One-page design note

**Name and identity.** Clue is a calm, friendly Bug Detective. Its intended user is a beginner learning how Python requirements relate to tests. The detective personality changes short labels and tone without changing technical facts.

**Purpose.** Clue reads a small Python example's written requirements and supplied tests, then uses real test results to explain what happened. Choose a classroom case and ask your question to see the evidence and one useful next step.

**Scope.** One agent, one Streamlit page and two supplied tools. Required cases: calculator and task_counter; optional case: average. Visitors can edit requests but cannot provide executable code. Bundled examples, tests, tools and requirements remain unchanged.

**Tools.** `inspect_case(case_id)` returns actual source, written requirements and supplied tests. `run_checks(case_id)` executes the supplied pytest file and returns its real command, status, exit code and output, or timeout information.

**Workflow.**

1. The user selects one case and writes a task; a new run starts with empty evidence.
2. The controller sends the system prompt, case, task, tool descriptions, budget and prior observations to the selected model (DeepSeek or Gemini).
3. The model selects a JSON action and gives one short, checkable reason.
4. The controller validates the tool and selected case, executes the allowlisted tool and records its actual output.
5. The exact observation goes back to the selected model (DeepSeek or Gemini), which decides the next action or conclusion.
6. Final requires both inspection and checks. The controller verifies the quoted requirement, status and verbatim output excerpt before displaying the report.

**Limits and failures.** Each run permits at most four tool executions and five model calls, including rejected actions. SDK retries are disabled; model requests have a 30-second timeout, and the supplied test tool has a 15-second timeout. Startup, import, collection and timeout problems are not confirmed sample defects. Malformed actions and unsupported cases are rejected within the same budget.

**Presentation.** The trace shows action, brief reason, returned observation and next action. Reports separate observed evidence from suggestions. Identical successful session requests may be reused for ten minutes with an explicit cache label. Historical replay shows its original timestamp, request, model and replay label.

**Human judgment.** The developer decides requirements, acceptable behavior changes, whether findings are justified and whether new tests are in scope. For task_counter, missing fields or string values would expand its boolean-field contract; they are not demonstrated defects. Clue never automatically repairs the baseline.

**Current boundary.** Local data flow and UI tests are complete. Real model quality, public access and peer usability still need evaluation after owner configuration. The source prompt is `system_prompt.txt`; its personality rules never override returned evidence.

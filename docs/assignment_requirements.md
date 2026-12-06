# A small AI agent you can share and demonstrate

Build a web app that helps a beginner investigate a small Python program. Your instructor should be able to open your link, select a classroom example, click **Run my buddy**, and see the agent use tools and explain real test results.

**Suggested format:** pairs **(assign yourself to a group in Canvas)**, with an individual option. 

Give your buddy a name and a helpful personality. Choose a main identity: **Bug Detective**, **Test Coach**, or **Refactoring Buddy**. These are different ways to explain the same small tool-assisted investigation, not three separate projects. A Refactoring Buddy may suggest a cleaner version, but must first check behavior and must not automatically rewrite the bundled examples.

# What you are building

An ordinary chatbot produces an answer. Your agent must also request real tools, receive their results, and use those observations to decide what to report or do next. The application—not the language model itself—executes the tools.

Use an LLM/agent for action selection and explanations. Your program must give the model its tool results before the final answer. A single prompt that only says “act like an agent” is not enough. A hard-coded answer or fixed sequence with no model decision does not demonstrate live agent behavior.

The starter provides two tools, so you can focus on your agent and web interface:

- inspect_case(case_id) reads the actual source, written requirements, and supplied tests.
- run_checks(case_id) runs the supplied pytest tests and returns the real command, exit status, and output.

You must integrate both tools; you do not have to write a testing framework or invent a full test suite. Support the **calculator** and **task_counter** cases. The **average** case is an optional extra, connected to our lecture exercise.

# Keep the project small

The core project needs one agent, a simple Streamlit interface, the two supplied tools, and a bounded action loop. No multi-agent system, C4 diagram, vector database, user account system, automatic deployment agent, or automatic source-code repair is required. Use only the bundled classroom code. Do not run arbitrary code pasted by visitors.

Do not alter the supplied cases or tests in your required demo. Some tests are meant to fail: your job is to explain the evidence accurately, not to make every sample pass. Optional repair comparisons must use separate copies and preserve the baseline.

# The click-and-try experience

Your home page must explain what the buddy does in two sentences. Include a case selector, an editable task box, **Run my buddy**, and **Reset**. Supply a default request, such as “Investigate this program and explain the most important result to a beginner.”

Show a short activity trace: the selected action, a brief reason, the returned tool result, and what happens next. Ask for short, checkable explanations—not an exhaustive reasoning transcript.

Finish with a readable report containing:

1. the selected case and relevant requirement;
2. the observed test status, with a short excerpt of actual test output;
3. the most important finding, or a statement that the supplied checks passed;
4. a suggested next step and one limitation.

Passing supplied tests does not prove the program is perfect. Do not invent a bug in the working example. If a test tool fails to start, distinguish that from a confirmed defect in the sample program.

# Step 1 — Try the tools before adding AI

Unzip the starter and open its folder. Use a virtual environment if possible:

# [Developer_Buddy_Student_Starter.zip](https://sit.instructure.com/courses/188776/files/18417830?wrap=1 "Developer_Buddy_Student_Starter.zip")[Download Developer_Buddy_Student_Starter.zip](https://sit.instructure.com/courses/188776/files/18417830/download?download_frd=1)

python -m venv .venv

\# macOS/Linux: source .venv/bin/activate

\# Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

python -m pytest -q tests/test_calculator.py

Read case_requirements.json before interpreting results. A nonzero test exit status is expected for some bundled examples. It should not crash your web app.

Try the tools directly:

from tools import inspect_case, run_checks

print(inspect_case("calculator"))

print(run_checks("calculator"))

A test case means: **Given these inputs, when I run the function, then this result or error should happen.** For example, given 7 and 2, when divide(7, 2) runs, the required result is 3.5. The supplied test compares the actual result with 3.5. For an expected error, pytest.raises(...) checks that the specified exception occurred. The first calculator test includes Arrange–Act–Assert comments as a model.

# Step 2 — Design your buddy

Write a one-page design note: your buddy's name, intended user, main identity, the two tools, and a simple numbered workflow. State what the developer must decide—for example, requirements, acceptable changes, and whether the evidence supports the finding.

Store your prompt in system_prompt.txt. Include the purpose, available tools, output format, and a reminder to base claims on returned evidence. Explain how your personality changes presentation without changing the technical facts.

# Step 3 — Connect a bounded agent loop

Use direct provider tool calling, or ask for JSON actions and dispatch them yourself. A framework is optional. A small loop is enough:

Send the task, case ID, prompt, and tool descriptions to the LLM.

Receive a tool action or final-answer request.

Validate the selected tool and case ID.

Execute the selected supplied tool and record its actual result.

Send that observation back to the LLM.

Repeat if needed; otherwise display an evidence-based final report.

Limit each run to **at most 4 tool executions and 5 model calls**. Require inspection and test evidence before a normal investigation concludes. Handle malformed actions, unsupported case IDs, timeouts, and unavailable model service with a helpful message. Do not loop forever or claim a test passed when it did not run.

Save one trace showing an observation affected the next decision or conclusion. For example, the model receives a failing test and then explains the failed requirement instead of declaring success. The instructor must also be able to see this trace in the deployed app.

# Step 4 — Make it enjoyable to use

Add your own name, tone, and simple visual style. You might make a calm pair-programmer, a detective notebook, or a test-coach dashboard. Clearly separate **observed evidence** from **suggested improvement**. Explain technical terms for a beginner.

Ask one classmate to try it without your help. Record one confusing part and one change you made. Attractive styling is welcome, but technical accuracy matters more than decoration or extra features.

# Step 5 — Deploy early

The suggested route is **Streamlit Community Cloud**, which currently offers free hosting. Students need Community Cloud and GitHub accounts to deploy; the instructor should not need an account to view a public app.

1. Create a small Streamlit app.py and run it locally with python -m streamlit run app.py. Add streamlit, your LLM provider SDK, and pytest to the app's requirements.txt; use versions you have tested.
2. Put the app, prompts, tools, cases, tests, and dependency file in a GitHub repository you control. Do not commit API keys, .venv, or .streamlit/secrets.toml.
3. At share.streamlit.io, create an app and select the repository, branch, and app.py entrypoint. Select a compatible Python version and deploy. 
4. Add your model credential in the platform's **Secrets** settings. Your server code may read it with st.secrets. The instructor must never be asked to provide a key. 
5. In app Sharing settings, choose **This app is public and searchable**. Submit the published https\://...streamlit.app address—not a GitHub URL or localhost address. 
6. Open the URL in a signed-out/private browser window and complete the main interaction. Test a fresh run and Reset. Ask a classmate to repeat this check.

Free hosting can sleep after inactivity. Streamlit currently sleeps apps after 12 hours without traffic, and a viewer can use its wake button. A brief public wake-up step is acceptable; requiring the student to turn on a laptop or restart a private server is not. Do not promise always-on service. 

Keep the app available through grading and for at least seven days after the due date, or until your instructor confirms grading is complete.

# Model access: No need to buy a subscription for this project

Free hosting and free model inference are separate. A chat subscription or free chatbot website does not automatically give your deployed app API access.

For eligible accounts, selected Gemini Developer API models currently have a Free Tier with rate limits; access can depend on region, verification, and current model availability. Choose a currently eligible model, record its name, and do not enable paid billing for this assignment.  Use only synthetic classroom code and nonconfidential task text.

Include a clearly labeled **Replay a saved run** feature for temporary outages. A replay shows an earlier result and must never appear to be a fresh run. It supplements the working live app; it does not replace live functionality unless your instructor approved the access alternative. Cache repeated identical requests where appropriate and show quota errors honestly.

# Step 6 — Check five small scenarios

Record each check using: **input/request → expected behavior → observed behavior → evidence → pass/fail**. Screenshots and short tool-output excerpts are enough; a full new automated test suite is not required.

1. **Calculator investigation.** Use the written requirements and supplied checks. Expect the app to inspect and run tests, explain any actual failure, and not claim everything passed.
2. **Working comparison.** Select task_counter. Expect the app to report what the supplied checks establish without inventing a confirmed bug.
3. **Change the request.** Ask for an explanation to a beginner or one suggested next test. Expect the answer to adapt while keeping actual evidence unchanged.
4. **Fresh session and Reset.** Run two different cases. Expect no previous case result to be presented as the new case's evidence.
5. **Service unavailable.** Temporarily disable your own model configuration or test an error handler. Expect a helpful error and an honestly labeled saved replay, not fabricated live success. Restore the live configuration before submission.

At least one record must show a suggestion you corrected, rejected, or limited using the requirements. If the agent gave no incorrect suggestion, explain one real limitation you identified instead of inventing a mistake.

# Submit

Submit the following:

- **First line: the public app URL.** Include one sentence explaining what to click.
- Source-code repository link, or a ZIP if the repository is private; include py, controller/model integration, tools.py, sample cases/tests, system_prompt.txt, and requirements.txt.
- A short report, maximum three pages: design note, five evaluation records, model/version, one observed-feedback trace, classmate feedback, and limitations. In pairs, state each person's contribution.
- A two-minute backup video or screen recording of one complete run, plus a saved replay accessible in the app. Neither replaces the public app.

Do not submit credentials. The instructor must not need to install packages, clone the repository, log in, enter an API key, or contact you to complete the normal demo.

# Grading

**Agent behavior and tool integration — 25 points.** Both tools actually run; returned observations reach the LLM; the trace shows evidence-informed behavior and bounded execution.

**Software-engineering relevance and accuracy — 20 points.** Findings match the sample requirements and real results. The working case is not falsely diagnosed. Advice separates behavior changes from refactoring.

**Evaluation and human judgment — 20 points.** Five check records are specific; Reset and unavailable-service behavior are tested; suggestions and limitations are assessed rather than copied blindly.

**Deployment and reproducibility — 20 points.** Public URL works without instructor setup; dependencies and server-side credentials are configured; source and backup evidence are complete. A normal free-host sleep/wake step is not a failure.

**Beginner-friendly experience and creativity — 10 points.** The buddy has a clear purpose, easy controls, understandable explanations, and an improvement based on peer feedback.

**Reflection and contribution — 5 points.** Explain one thing your buddy did well, one thing you still would not trust it to decide, and your contribution.
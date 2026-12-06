"""Streamlit entrypoint: python -m streamlit run app.py."""
import hashlib
import json
import time

import streamlit as st

from buddy.controller import ROOT, investigate, load_saved_runs, check_status
from buddy.provider import create_planner, ModelUnavailable
from buddy.settings import read_settings

DEFAULT_REQUEST = "Investigate this program and explain the most important result to a beginner."
CASES = ["calculator", "task_counter", "average"]
CACHE_SECONDS = 600

st.set_page_config(page_title="Clue · Your Bug Detective", page_icon="🔎", layout="centered")


def clear_active():
    st.session_state.pop("active_run", None)
    st.session_state.pop("display_mode", None)
    st.session_state.pop("notice", None)


def reset():
    clear_active()
    st.session_state["case_id"] = "calculator"
    st.session_state["task"] = DEFAULT_REQUEST
    st.session_state["run_cache"] = {}
    st.session_state["use_cache"] = True
    st.session_state["reset_notice"] = True


def cache_key(case_id, task, provider, model):
    paths = [ROOT / "system_prompt.txt", ROOT / "case_requirements.json", ROOT / "tools.py", ROOT / "buddy/config.py"]
    paths += list((ROOT / "sample_code").glob("*.py")) + list((ROOT / "tests").glob("*.py"))
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(path.read_bytes())
    digest.update(json.dumps([case_id, task, provider, model]).encode())
    return digest.hexdigest()


def show_run(run, mode):
    if mode == "replay":
        st.warning("SAVED REPLAY — an earlier live-model run. No model or tools are being executed now.")
    elif mode == "cache":
        st.info("CACHED LIVE RUN — reused from this session within 10 minutes. This is not a fresh run.")
    else:
        st.caption("LIVE ATTEMPT · Evidence below belongs only to this run.")
    st.subheader(f"Case notebook: {run['case_id']}")
    st.write("Original request: " + run["task"])
    st.caption(f"Captured {run['created_at']} · {run['provider']} · {run['model']} · SDK {run['sdk_version']}")
    left, right = st.columns(2)
    left.metric("Model calls", f"{run['model_calls']} / 5")
    right.metric("Tool executions", f"{run['tool_executions']} / 4")
    if run.get("error"):
        st.error(run["error"])
    st.subheader("Activity trace")
    if not run["trace"]:
        st.write("No tools were executed.")
    for index, event in enumerate(run["trace"], 1):
        with st.expander(f"{index}. {event['action']}", expanded=event["action"] != "inspect_case"):
            st.write("Reason: " + event["reason"])
            st.json(event["observation"], expanded=False)
            st.caption("Next: " + event["next"])
    inspection, checks = run.get("inspection"), run.get("checks")
    if inspection and "requirements" in inspection:
        with st.expander("Written requirements, source and supplied tests"):
            for rule in inspection["requirements"]:
                st.write("• " + rule)
            st.code(inspection["source_code"], language="python")
            st.code(inspection["test_code"], language="python")
    if checks:
        st.subheader("Observed evidence")
        status = check_status(checks)
        {"passed": st.success, "failed": st.warning, "tool_error": st.error}[status](
            {"passed": "Supplied checks passed.", "failed": "Supplied tests found a requirement failure.",
             "tool_error": "Test tool problem — a sample defect is not confirmed."}[status]
        )
        st.caption(f"Command: {checks.get('command', 'Not returned')} · Exit code: {checks.get('exit_code', 'Not returned')}")
        st.code(checks.get("output", "No output returned."), language="text")
    report = run.get("report")
    if report:
        st.subheader("Clue's report")
        st.write("Relevant requirement: " + report["requirement"])
        st.caption("Actual test-output excerpt")
        st.code(report["test_excerpt"], language="text")
        st.write(report["finding"])
        st.subheader("Suggested next step")
        st.write(report["next_step"])
        st.write("Limitation: " + report["limitation"])
        st.download_button(
            "Download saved live run", json.dumps(run, indent=2, ensure_ascii=False),
            file_name=f"{run['case_id']}_{run['run_id']}.json", mime="application/json",
        )


st.title("🔎 Clue")
st.caption("YOUR BEGINNER-FRIENDLY BUG DETECTIVE")
st.write(
    "Clue reads a small Python example's written requirements and supplied tests, "
    "then uses real test results to explain what happened. "
    "Choose a classroom case and ask your question to see the evidence and one useful next step."
)
st.session_state.setdefault("case_id", "calculator")
st.session_state.setdefault("task", DEFAULT_REQUEST)
st.session_state.setdefault("run_cache", {})
st.session_state.setdefault("session_runs", [])

try:
    model_settings = read_settings(st.secrets)
except ModelUnavailable as exc:
    st.error(str(exc))
    st.stop()
# Discard the displayed live result when owner configuration changes.
current_model = (model_settings.provider, model_settings.model)
if st.session_state.get("selected_model") != current_model:
    clear_active()
    st.session_state["selected_model"] = current_model
with st.sidebar:
    st.header("Inside the notebook")
    st.write("Identity: Bug Detective")
    st.write("Two tools: inspect_case and run_checks")
    st.caption("A test compares what a function actually does with its written requirement.")
    st.caption("Only bundled classroom code runs. Clue does not edit the examples.")
    st.caption(f"Provider: {model_settings.provider} · Model: {model_settings.model}")
    if model_settings.api_key:
        st.success("Server credential configured; access is checked when you run.")
    else:
        st.info("Live model awaiting owner configuration. Visitors do not need an API key.")

st.selectbox("Classroom case", CASES, key="case_id", on_change=clear_active,
             format_func=lambda case: f"{case} (optional extra)" if case == "average" else case)
st.text_area("What would you like to investigate?", key="task", max_chars=2000, on_change=clear_active)
st.checkbox("Reuse an identical successful run from this session for 10 minutes", key="use_cache", value=True)
run_col, reset_col = st.columns([3, 1])
run_clicked = run_col.button("Run my buddy", type="primary", use_container_width=True)
reset_col.button("Reset", on_click=reset, use_container_width=True)
if st.session_state.pop("reset_notice", False):
    st.success("Reset complete. The previous report and request cache were cleared.")

if run_clicked:
    clear_active()
    selected, request = st.session_state["case_id"], st.session_state["task"]
    if not request.strip():
        st.session_state["notice"] = "Enter an investigation request first."
    else:
        fingerprint = cache_key(selected, request, model_settings.provider, model_settings.model)
        cached = st.session_state["run_cache"].get(fingerprint)
        if st.session_state["use_cache"] and cached and time.time() - cached["at"] < CACHE_SECONDS:
            st.session_state["active_run"] = cached["run"]
            st.session_state["display_mode"] = "cache"
        else:
            try:
                planner = create_planner(model_settings)
            except ModelUnavailable as exc:
                st.session_state["notice"] = str(exc)
            else:
                progress = st.empty()
                try:
                    with st.spinner("Clue is investigating the selected case…"):
                        result = investigate(selected, request, planner, on_event=lambda e: progress.caption(f"{e['action']}: {e['reason']}"))
                finally:
                    planner.close()
                    progress.empty()
                st.session_state["active_run"] = result
                st.session_state["display_mode"] = "live"
                if result["status"] == "complete":
                    cache = st.session_state["run_cache"]
                    cache[fingerprint] = {"at": time.time(), "run": result}
                    while len(cache) > 6:
                        del cache[next(iter(cache))]
                    st.session_state["session_runs"] = [result] + st.session_state["session_runs"][:5]

if st.session_state.get("notice"):
    st.error(st.session_state["notice"])

st.divider()
st.subheader("Replay a saved run")
saved = {r["run_id"]: r for r in load_saved_runs() + st.session_state["session_runs"]}
available = [r for r in saved.values() if r["case_id"] == st.session_state["case_id"]]
if available:
    replay_id = st.selectbox("Earlier live runs for the selected case", list(range(len(available))),
                             format_func=lambda n: f"{available[n]['created_at']} · {available[n]['provider']} · {available[n]['model']}")
    if st.button("Replay a saved run"):
        clear_active()
        st.session_state["active_run"] = available[replay_id]
        st.session_state["display_mode"] = "replay"
else:
    st.caption("No saved live run is available for this case yet. A successful live run can be downloaded and bundled by the owner for outages.")
    st.button("Replay a saved run", disabled=True)

active = st.session_state.get("active_run")
if active and active["case_id"] == st.session_state["case_id"]:
    show_run(active, st.session_state.get("display_mode", "live"))

"""Bounded agent loop. The model selects; only this process executes tools."""
from datetime import datetime, timezone
from pathlib import Path
import copy
import json
import re
import uuid

from pydantic import ValidationError

from tools import CASES, TOOL_DESCRIPTIONS, inspect_case, run_checks
from buddy.provider import ModelUnavailable, LIVE_PROVIDERS
from buddy.schema import Action, Report

ROOT = Path(__file__).resolve().parents[1]
MAX_TOOLS = 4
MAX_MODEL_CALLS = 5
TOOL_DISPATCH = {"inspect_case": inspect_case, "run_checks": run_checks}


def check_status(checks: dict) -> str:
    """pytest execution/collection problems are not confirmed sample defects."""
    if checks.get("status") == "passed" and checks.get("exit_code") == 0:
        return "passed"
    output = checks.get("output", "")
    if (checks.get("exit_code") == 1
            and re.search(r"\b\d+ failed\b", output)
            and "FAILED " in output):
        return "failed"
    return "tool_error"


def validate_report(report: Report, inspection: dict, checks: dict):
    if not inspection or not checks:
        raise ValueError("Inspect the case and run its checks before concluding.")
    if "requirements" not in inspection:
        raise ValueError("Inspection did not succeed. Retry inspection before concluding.")
    if report.requirement not in inspection["requirements"]:
        raise ValueError("Quote one relevant written requirement exactly from inspect_case.")
    if report.test_status != check_status(checks):
        raise ValueError("Report test_status must match the actual tool result: " + check_status(checks))
    if not report.test_excerpt.strip() or report.test_excerpt not in checks.get("output", ""):
        raise ValueError("Use a short verbatim excerpt from the actual run_checks output.")


def investigate(case_id: str, task: str, planner, on_event=None) -> dict:
    run = {
        "schema_version": 1, "run_id": str(uuid.uuid4()), "mode": "live",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id, "task": task,
        "provider": planner.provider, "model": planner.model,
        "sdk_version": planner.sdk_version,
        "model_calls": 0, "tool_executions": 0, "trace": [],
        "model_responses": [],
        "inspection": None, "checks": None, "report": None,
        "status": "incomplete", "error": None,
    }
    if case_id not in CASES:
        run["error"] = "Unsupported case. Choose a bundled classroom example."
        return run
    if not isinstance(task, str) or not task.strip() or len(task) > 2000:
        run["error"] = "Enter a request between 1 and 2,000 characters."
        return run
    prompt = (ROOT / "system_prompt.txt").read_text(encoding="utf-8")
    history = []

    def record(event):
        if run["trace"]:
            run["trace"][-1]["next"] = event["action"]
        run["trace"].append(event)
        if on_event:
            on_event(copy.deepcopy(event))

    for _ in range(MAX_MODEL_CALLS):
        context = {
            "selected_case": case_id, "request": task,
            "available_tools": TOOL_DESCRIPTIONS,
            "tool_executions_remaining": MAX_TOOLS - run["tool_executions"],
            "model_calls_remaining_including_this_one": MAX_MODEL_CALLS - run["model_calls"],
            "history": history,
        }
        run["model_calls"] += 1
        try:
            raw = planner.choose(prompt, context)
            metadata = getattr(planner, "last_response_metadata", None)
            if metadata:
                run["model_responses"].append(copy.deepcopy(metadata))
        except ModelUnavailable as exc:
            run["error"] = str(exc)
            record({"action": "service_error", "reason": "Live model unavailable.", "observation": {"error": run["error"]}, "next": "Stopped; saved replay may be opened separately."})
            return run
        except Exception:
            run["error"] = "The model adapter failed. Try later or replay a saved run."
            return run
        try:
            action = Action.model_validate_json(raw)
            if action.case_id != case_id:
                raise ValueError("Use only the selected case_id: " + case_id)
            if action.action != "final" and action.report is not None:
                raise ValueError("Only the final action may contain a report.")
            if action.action == "final":
                if action.report is None:
                    raise ValueError("A final action needs a structured report.")
                validate_report(action.report, run["inspection"], run["checks"])
                run["report"] = action.report.model_dump()
                run["status"] = "complete"
                record({"action": "final", "reason": action.reason, "observation": run["report"], "next": "Review evidence and suggested next step."})
                return run
            if run["tool_executions"] >= MAX_TOOLS:
                raise ValueError("Tool limit reached. Request final using collected evidence.")
        except (ValidationError, ValueError, TypeError):
            # Do not echo untrusted malformed text or exception payloads into UI/logs.
            feedback = ("Action rejected: return valid schema JSON, use the selected case, "
                        "stay within budget, and inspect plus run checks before final. "
                        "Final requirement must be an exact written rule; status and excerpt must match tool output.")
            history.append({"role": "controller", "feedback": feedback})
            record({"action": "rejected_action", "reason": "Action or report failed validation.", "observation": {"error": feedback}, "next": "Ask the model to correct its action within remaining budget."})
            continue
        history.append({"role": "model", "action": action.model_dump()})
        run["tool_executions"] += 1
        try:
            observation = TOOL_DISPATCH[action.action](case_id)
        except Exception:
            observation = {"case_id": case_id, "status": "tool_error", "output": "The bundled tool could not start or read its files. No sample defect is established."}
        if action.action == "inspect_case":
            run["inspection"] = observation
        else:
            run["checks"] = observation
        history.append({"role": "tool", "tool": action.action, "observation": observation})
        record({"action": action.action, "reason": action.reason, "observation": observation, "next": "Return this observation to the model."})
    run["error"] = "Stopped at the 5-model-call limit without a validated report. Collected evidence is shown below; no successful investigation is claimed."
    if run["trace"]:
        run["trace"][-1]["next"] = "Stopped at the model-call limit."
    return run


def validate_saved_run(run: dict) -> dict:
    """Only a complete live-model run can be presented as a historical replay."""
    if not isinstance(run, dict) or run.get("schema_version") != 1:
        raise ValueError("Unsupported saved-run format.")
    if (run.get("mode") != "live" or run.get("status") != "complete"
            or run.get("provider") not in LIVE_PROVIDERS):
        raise ValueError("Only a completed Gemini or DeepSeek live run may be replayed.")
    if run.get("case_id") not in CASES:
        raise ValueError("Unsupported replay case.")
    if not (1 <= run.get("model_calls", 0) <= MAX_MODEL_CALLS
            and 2 <= run.get("tool_executions", 0) <= MAX_TOOLS):
        raise ValueError("Invalid replay execution counts.")
    for field in ("task", "model", "created_at", "run_id"):
        if not isinstance(run.get(field), str) or not run[field]:
            raise ValueError("Missing replay metadata.")
    datetime.fromisoformat(run["created_at"])
    inspection, checks = run.get("inspection"), run.get("checks")
    if not isinstance(inspection, dict) or not isinstance(checks, dict):
        raise ValueError("Missing replay evidence.")
    if any(item.get("case_id") != run["case_id"] for item in (inspection, checks)):
        raise ValueError("Replay evidence belongs to a different case.")
    report = Report.model_validate(run["report"])
    validate_report(report, inspection, checks)
    trace = run.get("trace")
    if not isinstance(trace, list) or not trace or len(trace) > MAX_MODEL_CALLS:
        raise ValueError("Invalid replay trace.")
    actions = [item["action"] for item in trace]
    if not {"inspect_case", "run_checks", "final"}.issubset(actions) or actions[-1] != "final":
        raise ValueError("Incomplete replay trace.")
    return run


def load_saved_runs(folder: Path | None = None) -> list[dict]:
    results = []
    for path in sorted((folder or ROOT / "saved_runs").glob("*.json")):
        try:
            if path.stat().st_size > 200000:
                continue
            results.append(validate_saved_run(json.loads(path.read_text(encoding="utf-8"))))
        except (ValueError, TypeError, KeyError, OSError, AttributeError):
            continue
    return results

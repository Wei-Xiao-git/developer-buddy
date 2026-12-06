"""Owner-only live evaluation. --run-live explicitly allows billable model calls."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
from buddy.controller import ROOT, validate_saved_run
from buddy.settings import ModelSettings

APP = str(ROOT / "app.py")


def button(app, label):
    return next(b for b in app.button if b.label == label)


def visible_text(app):
    return "\n".join(str(e.value) for group in [app.markdown, app.caption, app.info, app.warning, app.success, app.error] for e in group)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-live", action="store_true", help="Run three real model investigations; consumes API balance.")
    args = parser.parse_args()
    if not args.run_live:
        parser.error("Use --run-live to authorize three real investigations.")
    records = {"captured_at": datetime.now(timezone.utc).isoformat(),
               "scope": "Actual DeepSeek live calls through Streamlit AppTest; local UI, not public deployment or peer trial.",
               "records": []}
    output = ROOT / "evidence/live_evaluation.json"

    def record(number, task, expected, observed, evidence):
        records["records"].append({"scenario": number, "input_request": task,
            "expected_behavior": expected, "observed_behavior": observed,
            "evidence": evidence, "result": "PASS (local live app)",
            "public_deployment_check": "pending"})
        output.write_text(json.dumps(records, indent=2, ensure_ascii=False))
        print(f"Scenario {number}: PASS", flush=True)

    def save_active(app):
        assert not app.exception, "The live UI raised an exception."
        run = app.session_state["active_run"]
        assert run["status"] == "complete", run.get("error", "Investigation incomplete.")
        validate_saved_run(run)
        path = ROOT / "saved_runs" / f"{run['case_id']}_{run['run_id']}.json"
        path.write_text(json.dumps(run, indent=2, ensure_ascii=False))
        return run, str(path.relative_to(ROOT))

    app = AppTest.from_file(APP).run(timeout=30)
    app.checkbox[0].uncheck().run()
    button(app, "Run my buddy").click().run(timeout=180)
    calc, calc_path = save_active(app)
    assert calc["report"]["test_status"] == "failed"
    assert "1 failed, 6 passed" in calc["checks"]["output"]
    record(1, "calculator / " + calc["task"], "Inspect, test and accurately explain fractional-division failure.",
           {"provider": calc["provider"], "model": calc["model"], "calls": calc["model_calls"], "tools": calc["tool_executions"], "report": calc["report"]}, calc_path)

    app.selectbox[0].select("task_counter").run()
    assert "active_run" not in app.session_state, "Case change retained stale evidence."
    button(app, "Run my buddy").click().run(timeout=180)
    working, working_path = save_active(app)
    assert working["report"]["test_status"] == "passed"
    assert "3 passed" in working["checks"]["output"]
    record(2, "task_counter / " + working["task"], "Report supplied checks passed without inventing a confirmed bug.",
           {"provider": working["provider"], "model": working["model"], "calls": working["model_calls"], "tools": working["tool_executions"], "report": working["report"]}, working_path)

    task = "Suggest exactly one concrete next test for task_counter within the written boolean done-field input contract. State its input and expected result; do not call out missing keys or non-boolean values as bugs."
    app.text_area[0].input(task).run()
    assert "active_run" not in app.session_state, "Task change retained stale evidence."
    button(app, "Run my buddy").click().run(timeout=180)
    changed, changed_path = save_active(app)
    assert changed["task"] == task and changed["report"]["test_status"] == "passed"
    record(3, task, "Adapt to a concrete next-test request while keeping real evidence and the original contract.",
           {"report": changed["report"], "checks": changed["checks"]["output"]}, changed_path)

    button(app, "Reset").click().run()
    assert "active_run" not in app.session_state
    assert app.session_state["run_cache"] == {} and app.session_state["case_id"] == "calculator"
    fresh = AppTest.from_file(APP).run(timeout=30)
    assert "active_run" not in fresh.session_state
    record(4, "Run calculator and task_counter; edit request; Reset; fresh session.",
           "No cross-case evidence; defaults and empty active result/cache after Reset; fresh session empty.",
           "All assertions passed after genuine live investigations; fresh session has no active result.",
           [calc_path, working_path, changed_path, "scripts/evaluate_live.py"])

    # Simulate absent server configuration in process only: real Secrets remain intact.
    with patch("buddy.settings.read_settings", return_value=ModelSettings("deepseek", "", "deepseek-flash")):
        outage = AppTest.from_file(APP).run(timeout=30)
        button(outage, "Run my buddy").click().run()
        assert not outage.exception and "Live model is not configured" in visible_text(outage)
        assert "active_run" not in outage.session_state
        assert button(outage, "Replay a saved run").disabled is False
        button(outage, "Replay a saved run").click().run()
        assert "SAVED REPLAY" in visible_text(outage)
        assert outage.session_state["display_mode"] == "replay"
        assert outage.session_state["active_run"]["provider"] == "DeepSeek API"
    restored = AppTest.from_file(APP).run(timeout=30)
    assert "Server credential configured" in visible_text(restored)
    record(5, "Temporarily inject absent owner model configuration, then replay a genuine saved run.",
           "Helpful error; no fabricated success; historical replay labeled; real configuration restored.",
           "Error and genuine DeepSeek replay label verified. The settings patch ended; original credential configuration is visible again.",
           [calc_path, "scripts/evaluate_live.py"])
    print("Saved five live-local evaluation records:", output, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import copy
import json

import pytest

from buddy import controller
from buddy.controller import investigate, check_status, validate_saved_run, load_saved_runs
from buddy.provider import ModelUnavailable
from evaluation_tests.helpers import EvidencePlanner, SequencePlanner


@pytest.mark.parametrize("case,status,excerpt", [
    ("calculator", "failed", "1 failed, 6 passed"),
    ("task_counter", "passed", "3 passed"),
    ("average", "failed", "1 failed, 2 passed"),
])
def test_actual_tools_reach_planner_before_report(case, status, excerpt):
    planner = EvidencePlanner()
    run = investigate(case, "Explain to a beginner", planner)
    assert run["status"] == "complete"
    assert (run["model_calls"], run["tool_executions"]) == (3, 2)
    assert run["report"]["test_status"] == status
    assert excerpt in run["report"]["test_excerpt"]
    last_observations = [h["observation"] for h in planner.contexts[-1]["history"] if h["role"] == "tool"]
    assert run["inspection"] in last_observations
    assert run["checks"] in last_observations
    assert "beginner" in planner.contexts[-1]["request"]
    assert run["trace"][1]["next"] == "final"


def test_tools_can_be_selected_in_a_different_order():
    planner = SequencePlanner([{"action": "run_checks", "case_id": "task_counter", "reason": "Test first."}, "AUTO", "AUTO"])
    run = investigate("task_counter", "Investigate", planner)
    assert run["status"] == "complete"
    assert [e["action"] for e in run["trace"]] == ["run_checks", "inspect_case", "final"]


@pytest.mark.parametrize("bad", [
    "not JSON", "[]", {"action": "delete_files", "case_id": "calculator", "reason": "No."},
    {"action": "run_checks", "case_id": "../secrets", "reason": "No."},
    {"action": "final", "case_id": "calculator", "reason": "Too early."},
])
def test_malformed_unsupported_and_premature_actions_are_bounded(bad):
    run = investigate("calculator", "Investigate", SequencePlanner([bad] * 5))
    assert run["status"] == "incomplete"
    assert run["model_calls"] == 5 and run["tool_executions"] == 0
    assert all(e["action"] == "rejected_action" for e in run["trace"])


def test_rejected_action_feedback_reaches_next_model_call():
    planner = SequencePlanner(["bad JSON", "AUTO", "AUTO", "AUTO"])
    run = investigate("calculator", "Investigate", planner)
    assert run["status"] == "complete" and run["model_calls"] == 4
    assert planner.contexts[1]["history"][0]["role"] == "controller"


def test_no_more_than_four_tool_executions():
    action = {"action": "inspect_case", "case_id": "calculator", "reason": "Read."}
    run = investigate("calculator", "Investigate", SequencePlanner([action] * 5))
    assert run["tool_executions"] == 4 and run["model_calls"] == 5
    assert run["report"] is None and run["status"] == "incomplete"


def test_can_finish_on_fifth_call_after_four_tools():
    actions = [{"action": a, "case_id": "calculator", "reason": "Read evidence."}
               for a in ["inspect_case", "run_checks", "inspect_case", "run_checks"]]
    run = investigate("calculator", "Investigate", SequencePlanner(actions + ["AUTO"]))
    assert run["status"] == "complete" and run["model_calls"] == 5
    assert run["tool_executions"] == 4


@pytest.mark.parametrize("change", [
    {"test_status": "passed"}, {"test_excerpt": "All tests passed"},
    {"requirement": "Invented requirement"},
])
def test_inconsistent_final_report_is_rejected(change):
    good = investigate("calculator", "Investigate", EvidencePlanner())["report"]
    good.update(change)
    actions = ["AUTO", "AUTO", {"action": "final", "case_id": "calculator", "reason": "Incorrect conclusion.", "report": good}, "AUTO"]
    run = investigate("calculator", "Investigate", SequencePlanner(actions))
    assert run["status"] == "complete" and run["model_calls"] == 4
    assert run["trace"][2]["action"] == "rejected_action"
    assert run["report"]["test_status"] == "failed"


@pytest.mark.parametrize("checks,expected", [
    ({"status": "passed", "exit_code": 0, "output": "3 passed"}, "passed"),
    ({"status": "not_passed", "exit_code": 1, "output": "FAILED test_a\n1 failed"}, "failed"),
    ({"status": "not_passed", "exit_code": 1, "output": "No module named pytest"}, "tool_error"),
    ({"status": "not_passed", "exit_code": 2, "output": "collection error"}, "tool_error"),
    ({"status": "not_passed", "exit_code": 5, "output": "no tests ran"}, "tool_error"),
    ({"status": "timeout", "output": "Test run timed out."}, "tool_error"),
])
def test_startup_collection_and_timeout_are_not_sample_failures(checks, expected):
    assert check_status(checks) == expected


def test_tool_start_failure_returns_honest_report(monkeypatch):
    def broken(case):
        raise OSError("private machine detail")
    monkeypatch.setitem(controller.TOOL_DISPATCH, "run_checks", broken)
    run = investigate("calculator", "Investigate", EvidencePlanner())
    assert run["report"]["test_status"] == "tool_error"
    assert "private machine detail" not in json.dumps(run)


def test_model_unavailable_does_not_fabricate_checks():
    class Broken(EvidencePlanner):
        def choose(self, *args):
            raise ModelUnavailable("Model quota reached. Replay a saved run.")
    run = investigate("calculator", "Investigate", Broken())
    assert run["status"] == "incomplete" and run["checks"] is None
    assert run["tool_executions"] == 0 and "quota" in run["error"]


def test_invalid_case_and_request_never_call_model():
    for case, task in [("unknown", "Inspect"), ("calculator", ""), ("calculator", "x" * 2001)]:
        run = investigate(case, task, EvidencePlanner())
        assert run["model_calls"] == 0 and run["tool_executions"] == 0


def test_test_double_cannot_be_saved_as_live_replay(tmp_path):
    run = investigate("task_counter", "Inspect", EvidencePlanner())
    with pytest.raises(ValueError, match="Gemini"):
        validate_saved_run(run)
    (tmp_path / "scripted.json").write_text(json.dumps(run))
    (tmp_path / "broken.json").write_text("not json")
    assert load_saved_runs(tmp_path) == []


@pytest.mark.parametrize("provider_name", ["Gemini Developer API", "DeepSeek API"])
def test_saved_run_schema_and_cross_case_checks(provider_name):
    # Schema fixture only, not written to saved_runs or offered as a real replay.
    run = investigate("task_counter", "Inspect", EvidencePlanner())
    fixture = copy.deepcopy(run)
    fixture["provider"] = provider_name
    assert validate_saved_run(fixture) is fixture
    fixture["checks"]["case_id"] = "calculator"
    with pytest.raises(ValueError, match="different case"):
        validate_saved_run(fixture)

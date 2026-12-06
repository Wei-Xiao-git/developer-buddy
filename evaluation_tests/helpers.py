"""Explicit test doubles. These are NOT live-model demonstrations or saved replays."""
import copy
import json

from buddy.controller import check_status


class EvidencePlanner:
    provider = "Scripted test double — not a live LLM"
    model = "test-double"
    sdk_version = "not-applicable"
    contexts = []

    def __init__(self, *args):
        self.contexts = []

    def choose(self, prompt, context):
        self.contexts.append(copy.deepcopy(context))
        case = context["selected_case"]
        observations = {h["tool"]: h["observation"] for h in context["history"] if h["role"] == "tool"}
        for tool in ("inspect_case", "run_checks"):
            if tool not in observations:
                return json.dumps({"action": tool, "case_id": case, "reason": "Test harness requests actual evidence."})
        inspection, checks = observations["inspect_case"], observations["run_checks"]
        status = check_status(checks)
        finding = {"passed": "The supplied checks passed; this does not prove all possible inputs work.",
                   "failed": "An actual supplied test failed; see the exact assertion in the observation.",
                   "tool_error": "The test tool could not complete; no sample defect is confirmed."}[status]
        next_step = "One suggested next test: check a longer valid input within the written contract."
        if "beginner" in context["request"].lower():
            finding += " A test compares an actual result with the required result."
        return json.dumps({"action": "final", "case_id": case,
                           "reason": "Test-double conclusion changes with the returned check status.",
                           "report": {"requirement": inspection["requirements"][0], "test_status": status,
                                      "test_excerpt": checks["output"].strip().splitlines()[-1],
                                      "finding": finding, "next_step": next_step,
                                      "limitation": "This scripted harness verifies plumbing, not real LLM reasoning or language quality."}})

    def close(self):
        pass


class SequencePlanner(EvidencePlanner):
    def __init__(self, actions):
        super().__init__()
        self.actions = iter(actions)

    def choose(self, prompt, context):
        item = next(self.actions)
        if item == "AUTO":
            return super().choose(prompt, context)
        self.contexts.append(copy.deepcopy(context))
        return item if isinstance(item, str) else json.dumps(item)

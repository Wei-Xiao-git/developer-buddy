"""Reproduce local checks while preserving intentionally failing sample tests."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import inspect_case, run_checks
from buddy.controller import check_status, investigate
from evaluation_tests.helpers import EvidencePlanner


def main():
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)
    manifest = json.loads((evidence / "starter_manifest.json").read_text())
    integrity = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
                 for name, expected in manifest["files"].items()}
    baseline = {case: {"inspection": inspect_case(case), "checks": run_checks(case)}
                for case in ("calculator", "task_counter", "average")}
    (evidence / "baseline_tools.json").write_text(json.dumps({
        "kind": "tool-only baseline; not an LLM run",
        "captured_at": datetime.now(timezone.utc).isoformat(), "cases": baseline,
    }, indent=2))
    # Record a transparent wiring trace. It is deliberately not a saved live run.
    scripted_trace = investigate("calculator", "Explain the most important result to a beginner.", EvidencePlanner())
    (evidence / "controller_test_double_trace.json").write_text(json.dumps({
        "notice": "SCRIPTED TEST DOUBLE WITH REAL TOOLS. Not a live LLM run; not submission replay evidence.",
        "run": scripted_trace,
    }, indent=2))
    command = [sys.executable, "-m", "pytest", "-q", "evaluation_tests", "--tb=short",
               "--junitxml=evidence/application_tests.xml"]
    checked = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=120)
    log = checked.stdout + checked.stderr
    (evidence / "application_tests.txt").write_text(log)
    print(log)
    statuses = {case: check_status(result["checks"]) for case, result in baseline.items()}
    correct_baseline = statuses == {"calculator": "failed", "task_counter": "passed", "average": "failed"}
    pending = ["Public deployment and signed-out check", "Classmate feedback", "Team-recorded backup video", "Student attribution and final report"]
    if not (evidence / "live_evaluation.json").exists():
        pending = ["Live model checks", "Genuine saved live replay"] + pending
    summary = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(), "platform": platform.platform(),
        "starter_files_unchanged": integrity, "baseline_statuses": statuses,
        "application_test_exit_code": checked.returncode,
        "application_test_command": "python -m pytest -q evaluation_tests --tb=short --junitxml=evidence/application_tests.xml",
        "scope": "Local integration and UI tests with explicit model test doubles; no live Gemini or DeepSeek request.",
        "pending": pending,
        "local_checks_passed": all(integrity.values()) and correct_baseline and checked.returncode == 0,
    }
    (evidence / "local_verification.json").write_text(json.dumps(summary, indent=2))
    print("Starter unchanged:", all(integrity.values()))
    print("Expected classroom results:", statuses)
    return 0 if summary["local_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

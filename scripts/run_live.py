"""Owner CLI: record a genuine model/tool run for deployment replay."""
import argparse
import json
from pathlib import Path
import sys
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from buddy.controller import ROOT, investigate, validate_saved_run
from buddy.provider import create_planner, ModelUnavailable
from buddy.settings import read_settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["calculator", "task_counter", "average"])
    parser.add_argument("--task", default="Investigate this program and explain the most important result to a beginner.")
    args = parser.parse_args()
    secrets_file = ROOT / ".streamlit/secrets.toml"
    secrets = tomllib.loads(secrets_file.read_text()) if secrets_file.exists() else {}
    try:
        settings = read_settings(secrets)
        print("Selected provider:", settings.provider, "| Model:", settings.model)
        planner = create_planner(settings)
    except ModelUnavailable as exc:
        print(str(exc))
        return 2
    try:
        run = investigate(args.case, args.task, planner,
                          on_event=lambda e: print(e["action"], "—", e["reason"]))
    finally:
        planner.close()
    if run["status"] != "complete":
        print(run["error"])
        # Partial evidence is useful but is never bundled as a successful replay.
        path = ROOT / "evidence" / f"incomplete_{run['run_id']}.json"
        path.write_text(json.dumps(run, indent=2, ensure_ascii=False))
        return 1
    validate_saved_run(run)
    destination = ROOT / "saved_runs" / f"{args.case}_{run['run_id']}.json"
    destination.write_text(json.dumps(run, indent=2, ensure_ascii=False))
    print("Saved genuine live run:", destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

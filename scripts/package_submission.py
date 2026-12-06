"""Build a source/evidence ZIP with an explicit allowlist; never include secrets."""
import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {
    "app.py", "tools.py", "case_requirements.json", "system_prompt.txt",
    "requirements.txt", "requirements-lock.txt", "pyproject.toml", "README.md",
    "report_template.md", ".gitignore",
}
DIRECTORIES = {"buddy", "sample_code", "tests", "evaluation_tests", "scripts", "docs", "evidence", "saved_runs"}
EXTENSIONS = {".py", ".md", ".json", ".xml", ".txt", ".pdf"}
CONFIG_FILES = {".streamlit/config.toml", ".streamlit/secrets.toml.example"}


def package(destination: Path):
    destination = destination.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    included = []
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file() or path.is_symlink() or path.resolve() == destination:
                continue
            relative = path.relative_to(ROOT)
            if any(p in {".venv", ".git", "__pycache__", ".pytest_cache", "work"} for p in relative.parts):
                continue
            name = relative.as_posix()
            allowed = (name in ROOT_FILES or name in CONFIG_FILES
                       or relative.parts[0] in DIRECTORIES and path.suffix in EXTENSIONS)
            if not allowed or name.endswith("secrets.toml") or ".env" in relative.parts:
                continue
            archive.write(path, "625_developer_buddy/" + name)
            included.append(name)
    print(f"Packaged {len(included)} files: {destination}")
    print("Review docs/submission_checklist.md for current live evidence and remaining deployment/human inputs.")
    return included


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    package(args.output)

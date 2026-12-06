# Genuine historical runs only

Genuine DeepSeek live runs were recorded on December 6, 2026. JSON files contain actual model-selected actions, unedited tool results and reports. The application loads them as explicitly labeled historical replays. No scripted test-double run is bundled here.

Choose DeepSeek or Gemini in `buddy/config.py`. Both providers' complete live runs are supported; older Gemini JSON files remain compatible. After configuring the authorized key, record a real run:

```sh
.venv/bin/python scripts/run_live.py calculator
.venv/bin/python scripts/run_live.py task_counter
```

The app loads validated JSON files here, including their original timestamp,
model, request, full tool observations, decisions and report. Commit at least one
reviewed run before deployment. The app labels replay and cached views explicitly.
Session runs are also replayable until that browser session ends. The download
button exports genuine completed runs; copy a reviewed export here to preserve it
across redeployment. Test-double traces in `evidence/` are never loaded here.

Validation checks structure and evidence consistency; it is not a cryptographic
proof of provider provenance. The repository owner is responsible for bundling
only unedited genuine live runs.

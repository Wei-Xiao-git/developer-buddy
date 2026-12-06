# Actual local-browser check

Date: 2026-12-05 (America/New_York). Target: `http://127.0.0.1:8501/`.

- The real page loaded with Clue identity, two-sentence introduction, case selector, editable request, Run my buddy and Reset. The narrow browser layout displayed the controls without a broken layout.
- Clicking Run without credentials visibly returned: “Live model is not configured. The app owner must configure GEMINI_API_KEY on the server. You do not need to enter a key. Use Replay a saved run if a previous run is available.”
- The page stated that no saved live run existed and disabled replay. No fake successful investigation appeared.
- Clicking Reset removed the error and visibly returned: “Reset complete. The previous report and request cache were cleared.”

This is developer validation of the actual local page, not a classmate trial, a public deployment check or a live-model investigation.

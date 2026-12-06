# Deployment — owner steps after the local stage

Public deployment has not been attempted during this local-only stage. The instructor must be able to use the normal public app without a key or account.

1. Choose `deepseek` or `gemini` in `buddy/config.py` and configure the corresponding authorized API key using local `.streamlit/secrets.toml` or platform Secrets. Default: DeepSeek `deepseek-flash`; Gemini remains available. See `model_configuration.md`. No live account access has yet been verified. The original assignment billing wording remains in `assignment_requirements.md`; provider support does not claim teacher approval of a paid alternative.
2. Complete live calculator and task_counter investigations. Review the reports, then save a genuine live run using `scripts/run_live.py` or the app's JSON download. Place reviewed JSON in `saved_runs/`. Do not use a test-double fixture.
3. Put the source in a GitHub repository you control. Include the entrypoint, `buddy/`, prompts, tools, cases/tests, dependencies and genuine saved run. Exclude `.venv`, real secrets, `.env`, caches and credentials. `.gitignore` already covers these. The student created the repository at https://github.com/Wei-Xiao-git/developer-buddy.
4. At [Streamlit Community Cloud](https://share.streamlit.io/), create an app using the repository, branch and `app.py`. Choose Python 3.14 in Advanced settings if available, to match local testing. If choosing another version, rerun checks in that environment. Use `requirements.txt`; `requirements-lock.txt` is a local dependency snapshot rather than a cross-platform lock.
5. In platform Secrets, paste the authorized `DEEPSEEK_API_KEY` or `GEMINI_API_KEY`, plus any optional matching model override. Deploy and select public/searchable sharing. Never show credentials in screenshots or source.
6. Open the published `https://…streamlit.app` address signed out/private. Check both cases, edited task, Reset and saved replay. A GitHub URL or localhost URL does not satisfy public-app submission.
7. Ask a classmate to try it without assistance. Record their actual confusing point and one resulting change. Developer testing does not count as peer feedback.
8. Complete the report and actual two-minute backup recording. Keep the app available through grading and at least seven days after the due date, or until grading is confirmed. Free hosting can sleep; do not promise uninterrupted availability.

Reference: [official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [app settings and Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/app-settings).

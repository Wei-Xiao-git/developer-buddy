from pathlib import Path
import pytest

from streamlit.testing.v1 import AppTest

from buddy import controller, provider, settings
from evaluation_tests.helpers import EvidencePlanner

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def button(at, label):
    return next(b for b in at.button if b.label == label)


def text(at):
    return "\n".join(str(e.value) for group in [at.markdown, at.caption, at.info, at.warning, at.success, at.error] for e in group)


@pytest.mark.parametrize("selected", ["gemini", "deepseek"])
def test_ui_case_switch_request_cache_replay_reset_and_fresh_session(monkeypatch, selected):
    monkeypatch.setattr(provider, "GeminiPlanner" if selected == "gemini" else "DeepSeekPlanner", EvidencePlanner)
    monkeypatch.setattr(settings, "read_settings", lambda secrets: settings.ModelSettings(selected, "test-only", "test-double"))
    at = AppTest.from_file(APP).run(timeout=20)
    assert not at.exception
    button(at, "Run my buddy").click().run(timeout=20)
    assert not at.exception
    assert at.session_state["active_run"]["report"]["test_status"] == "failed"
    first_id = at.session_state["active_run"]["run_id"]
    button(at, "Run my buddy").click().run(timeout=20)
    assert at.session_state["display_mode"] == "cache"
    assert "CACHED LIVE RUN" in text(at)
    assert at.session_state["active_run"]["run_id"] == first_id
    at.selectbox[0].select("task_counter").run()
    assert "active_run" not in at.session_state
    button(at, "Run my buddy").click().run(timeout=20)
    run = at.session_state["active_run"]
    assert run["case_id"] == "task_counter" and run["checks"]["case_id"] == "task_counter"
    assert run["report"]["test_status"] == "passed"
    at.text_area[0].input("Suggest one next test within the written contract.").run()
    assert "active_run" not in at.session_state
    button(at, "Run my buddy").click().run(timeout=20)
    assert at.session_state["active_run"]["task"].startswith("Suggest one next test")
    assert at.session_state["active_run"]["report"]["test_status"] == "passed"
    button(at, "Replay a saved run").click().run()
    assert at.session_state["display_mode"] == "replay"
    assert "SAVED REPLAY" in text(at)
    button(at, "Reset").click().run()
    assert not at.exception
    assert "active_run" not in at.session_state
    assert at.session_state["case_id"] == "calculator"
    assert at.session_state["run_cache"] == {}
    fresh = AppTest.from_file(APP).run()
    assert "active_run" not in fresh.session_state


@pytest.mark.parametrize("selected,key_name", [("gemini", "GEMINI_API_KEY"), ("deepseek", "DEEPSEEK_API_KEY")])
def test_ui_missing_service_has_helpful_error_and_no_fake_replay(monkeypatch, selected, key_name):
    monkeypatch.setattr(controller, "load_saved_runs", lambda: [])
    monkeypatch.setattr(settings, "read_settings", lambda secrets: settings.ModelSettings(selected, "", "test-model"))
    at = AppTest.from_file(APP).run()
    button(at, "Run my buddy").click().run()
    assert not at.exception
    assert "Live model is not configured" in text(at)
    assert key_name in text(at)
    assert "active_run" not in at.session_state
    assert button(at, "Replay a saved run").disabled


def test_real_unconfigured_app_loads_without_crashing(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    original_read = settings.read_settings
    monkeypatch.setattr(settings, "read_settings", lambda secrets: original_read({}))
    at = AppTest.from_file(APP).run()
    assert not at.exception
    assert "awaiting owner configuration" in text(at)


def test_provider_switch_does_not_reuse_another_providers_cached_result(monkeypatch):
    class GeminiDouble(EvidencePlanner):
        provider = "Gemini Developer API"
    class DeepSeekDouble(EvidencePlanner):
        provider = "DeepSeek API"
    monkeypatch.setattr(provider, "GeminiPlanner", GeminiDouble)
    monkeypatch.setattr(provider, "DeepSeekPlanner", DeepSeekDouble)
    selected = {"provider": "gemini"}
    # Same model string intentionally: provider identity must isolate the cache.
    monkeypatch.setattr(settings, "read_settings", lambda secrets: settings.ModelSettings(selected["provider"], "test-only", "same-model"))
    at = AppTest.from_file(APP).run()
    button(at, "Run my buddy").click().run(timeout=20)
    original = at.session_state["active_run"]
    assert original["provider"] == "Gemini Developer API"
    selected["provider"] = "deepseek"
    at.run()
    assert "active_run" not in at.session_state
    button(at, "Run my buddy").click().run(timeout=20)
    assert not at.exception
    assert at.session_state["display_mode"] == "live"
    assert at.session_state["active_run"]["provider"] == "DeepSeek API"
    assert at.session_state["active_run"]["run_id"] != original["run_id"]

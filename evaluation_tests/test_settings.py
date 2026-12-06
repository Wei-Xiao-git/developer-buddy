import pytest

from buddy import config, provider
from buddy.provider import ModelUnavailable
from buddy.settings import ModelSettings, read_settings


@pytest.fixture(autouse=True)
def clean_model_env(monkeypatch):
    for name in ("DEEPSEEK_API_KEY", "DEEPSEEK_MODEL", "GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL"):
        monkeypatch.delenv(name, raising=False)


@pytest.mark.parametrize("selected", ["gemini", "deepseek"])
def test_code_selects_provider_even_when_both_keys_exist(monkeypatch, selected):
    monkeypatch.setattr(config, "MODEL_PROVIDER", selected)
    result = read_settings({"GEMINI_API_KEY": "gemini-test", "DEEPSEEK_API_KEY": "deepseek-test"})
    assert result.provider == selected
    assert result.api_key == selected + "-test"
    assert result.model == getattr(config, selected.upper() + "_MODEL")
    assert result.api_key not in repr(result)


@pytest.mark.parametrize("selected", ["gemini", "deepseek"])
def test_model_and_key_environment_override_secrets(monkeypatch, selected):
    monkeypatch.setattr(config, "MODEL_PROVIDER", selected)
    prefix = selected.upper()
    monkeypatch.setenv(prefix + "_API_KEY", "env-test")
    monkeypatch.setenv(prefix + "_MODEL", "env-model")
    result = read_settings({prefix + "_API_KEY": "secret-test", prefix + "_MODEL": "secret-model"})
    assert result.api_key == "env-test" and result.model == "env-model"


def test_gemini_google_key_alias_still_supported(monkeypatch):
    monkeypatch.setattr(config, "MODEL_PROVIDER", "gemini")
    result = read_settings({"GOOGLE_API_KEY": "google-test", "GEMINI_MODEL": "legacy-model"})
    assert result.api_key == "google-test" and result.model == "legacy-model"


def test_deepseek_never_uses_gemini_key_as_fallback(monkeypatch):
    monkeypatch.setattr(config, "MODEL_PROVIDER", "deepseek")
    assert read_settings({"GEMINI_API_KEY": "unused-key"}).api_key == ""


def test_invalid_provider_is_actionable(monkeypatch):
    monkeypatch.setattr(config, "MODEL_PROVIDER", "typo")
    with pytest.raises(ModelUnavailable, match="MODEL_PROVIDER"):
        read_settings({})


@pytest.mark.parametrize("selected", ["gemini", "deepseek"])
def test_factory_only_constructs_selected_adapter(monkeypatch, selected):
    calls = []
    def adapter(name):
        def build(key, model):
            calls.append((name, key, model))
            return name
        return build
    monkeypatch.setattr(provider, "GeminiPlanner", adapter("gemini"))
    monkeypatch.setattr(provider, "DeepSeekPlanner", adapter("deepseek"))
    assert provider.create_planner(ModelSettings(selected, "test-key", "chosen-model")) == selected
    assert calls == [(selected, "test-key", "chosen-model")]

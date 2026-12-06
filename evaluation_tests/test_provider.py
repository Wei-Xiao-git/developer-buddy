import json
from types import SimpleNamespace

import pytest
from google.genai import errors

from buddy import provider
from buddy.provider import GeminiPlanner, ModelUnavailable


def test_sdk_request_is_bounded_json_and_contains_observation(monkeypatch):
    captured = {}
    class Client:
        def __init__(self, **kwargs):
            captured.update(kwargs)
            self.models = self
        def generate_content(self, **kwargs):
            captured["request"] = kwargs
            return SimpleNamespace(text='{"action":"final"}')
        def close(self):
            captured["closed"] = True
    monkeypatch.setattr(provider.genai, "Client", Client)
    planner = GeminiPlanner("test-only-key")
    context = {"history": [{"role": "tool", "observation": {"output": "1 failed, 6 passed"}}]}
    assert planner.choose("Evidence first", context) == '{"action":"final"}'
    assert captured["http_options"].timeout == 30000
    assert captured["http_options"].retry_options.attempts == 1
    assert json.loads(captured["request"]["contents"]) == context
    assert captured["request"]["config"].response_mime_type == "application/json"
    assert captured["request"]["config"].automatic_continuation is False
    assert captured["request"]["config"].automatic_function_calling.disable is True
    planner.close()
    assert captured["closed"]


@pytest.mark.parametrize("code,expected", [(429, "quota"), (403, "access"), (404, "model"), (503, "unavailable")])
def test_provider_errors_are_safe_and_helpful(monkeypatch, code, expected):
    class Client:
        def __init__(self, **kwargs):
            self.models = self
        def generate_content(self, **kwargs):
            raise errors.ClientError(code, {"error": {"message": "secret-value-must-not-leak"}})
    monkeypatch.setattr(provider.genai, "Client", Client)
    with pytest.raises(ModelUnavailable) as caught:
        GeminiPlanner("test-key").choose("Prompt", {})
    assert expected in str(caught.value)
    assert "secret-value" not in str(caught.value)


def test_client_start_failure_is_a_helpful_error(monkeypatch):
    def broken(**kwargs):
        raise RuntimeError("sensitive config value")
    monkeypatch.setattr(provider.genai, "Client", broken)
    with pytest.raises(ModelUnavailable, match="could not start") as caught:
        GeminiPlanner("test-key")
    assert "sensitive" not in str(caught.value)


def test_network_timeout_is_a_helpful_error(monkeypatch):
    class Client:
        def __init__(self, **kwargs):
            self.models = self
        def generate_content(self, **kwargs):
            raise TimeoutError("private connection detail")
    monkeypatch.setattr(provider.genai, "Client", Client)
    with pytest.raises(ModelUnavailable, match="timed out"):
        GeminiPlanner("test-key").choose("Prompt", {})

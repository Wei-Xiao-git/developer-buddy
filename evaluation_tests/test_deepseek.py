"""Use the real SDK with an in-memory HTTP transport: no paid API requests."""
import json

import httpx2
import pytest

from buddy import provider
from buddy.controller import investigate
from buddy.provider import DeepSeekPlanner, ModelUnavailable
from evaluation_tests.helpers import EvidencePlanner


def install_transport(monkeypatch, handler):
    real_client = provider.openai.OpenAI
    clients = []
    def client(**kwargs):
        sdk = real_client(**kwargs, http_client=httpx2.Client(transport=httpx2.MockTransport(handler)))
        clients.append(sdk)
        return sdk
    monkeypatch.setattr(provider.openai, "OpenAI", client)
    return clients


def completion(content, finish_reason="stop"):
    return {"id": "test-completion", "object": "chat.completion", "created": 0,
            "model": "deepseek-flash", "choices": [{"index": 0, "finish_reason": finish_reason,
             "message": {"role": "assistant", "content": content}}]}


def test_real_sdk_sends_observations_and_runs_complete_bounded_investigation(monkeypatch):
    requests = []
    harness = EvidencePlanner()
    def respond(request):
        body = json.loads(request.content)
        requests.append(body)
        assert request.url.host == "api.deepseek.com"
        assert request.url.path == "/chat/completions"
        assert body["response_format"] == {"type": "json_object"}
        assert body["thinking"] == {"type": "disabled"}
        assert body["max_tokens"] == 4096 and body["stream"] is False
        assert '"test_excerpt"' in body["messages"][0]["content"]
        context = json.loads(body["messages"][1]["content"])
        action = harness.choose(body["messages"][0]["content"], context)
        return httpx2.Response(200, json=completion(action))
    clients = install_transport(monkeypatch, respond)
    planner = DeepSeekPlanner("test-only-key")
    try:
        run = investigate("calculator", "Explain to a beginner", planner)
    finally:
        planner.close()
    assert run["status"] == "complete" and run["report"]["test_status"] == "failed"
    assert run["provider"] == "DeepSeek API"
    assert len(requests) == run["model_calls"] == 3
    assert run["tool_executions"] == 2
    history = json.loads(requests[-1]["messages"][1]["content"])["history"]
    checks = next(h["observation"] for h in history if h.get("tool") == "run_checks")
    assert "1 failed, 6 passed" in checks["output"]
    assert clients[0].max_retries == 0 and clients[0].timeout == 30
    assert clients[0].is_closed()


@pytest.mark.parametrize("status,expected", [(400, "format"), (401, "authentication"), (402, "balance"),
                                          (403, "access"), (404, "model"), (422, "parameter"),
                                          (429, "rate limit"), (500, "unavailable"), (503, "unavailable")])
def test_http_errors_are_safe_and_never_retried(monkeypatch, status, expected):
    requests = []
    def respond(request):
        requests.append(request)
        return httpx2.Response(status, json={"error": {"message": "secret-value-must-not-leak", "type": "test"}})
    install_transport(monkeypatch, respond)
    planner = DeepSeekPlanner("test-only")
    try:
        with pytest.raises(ModelUnavailable) as caught:
            planner.choose("Return JSON", {})
        assert expected in str(caught.value)
        assert "secret-value" not in str(caught.value)
        assert len(requests) == 1
    finally:
        planner.close()


@pytest.mark.parametrize("content,finish,expected", [(None, "stop", "empty"), ("   ", "stop", "empty"),
                                                   ('{"action":', "length", "truncated")])
def test_empty_or_truncated_actions_do_not_become_reports(monkeypatch, content, finish, expected):
    install_transport(monkeypatch, lambda request: httpx2.Response(200, json=completion(content, finish)))
    planner = DeepSeekPlanner("test-only")
    try:
        with pytest.raises(ModelUnavailable, match=expected):
            planner.choose("Return JSON", {})
    finally:
        planner.close()


def test_timeout_has_helpful_error_and_no_retry(monkeypatch):
    requests = []
    def respond(request):
        requests.append(request)
        raise httpx2.ReadTimeout("private connection detail", request=request)
    install_transport(monkeypatch, respond)
    planner = DeepSeekPlanner("test-only")
    try:
        with pytest.raises(ModelUnavailable, match="timed out"):
            planner.choose("Return JSON", {})
        assert len(requests) == 1
    finally:
        planner.close()


def test_missing_key_does_not_construct_a_client(monkeypatch):
    def unexpected(**kwargs):
        pytest.fail("No client may be constructed without a selected-provider key.")
    monkeypatch.setattr(provider.openai, "OpenAI", unexpected)
    with pytest.raises(ModelUnavailable, match="DEEPSEEK_API_KEY"):
        DeepSeekPlanner("")

import json

import pytest

from app import llm


def test_retry_repeats_transient_failure_then_succeeds(monkeypatch):
    calls = {"count": 0}
    sleeps = []
    
    class APITimeoutError(Exception):
        pass

    def operation():
        calls["count"] += 1
        if calls["count"] < 3:
            raise APITimeoutError("temporary timeout")
        return {"ok": True}

    monkeypatch.setattr(llm.time, "sleep", sleeps.append)
    result = llm._with_retries(operation)

    assert result == {"ok": True}
    assert calls["count"] == 3
    assert sleeps == [0.5, 1.0]


def test_retry_fails_after_maximum_attempts(monkeypatch):
    calls = {"count": 0}
    
    class RateLimitError(Exception):
        pass

    def operation():
        calls["count"] += 1
        raise RateLimitError("still rate limited")

    monkeypatch.setattr(llm.time, "sleep", lambda _: None)
    with pytest.raises(RateLimitError):
        llm._with_retries(operation)
    assert calls["count"] == llm.MAX_ATTEMPTS


def test_non_transient_errors_fail_without_retry(monkeypatch):
    calls = {"count": 0}

    def operation():
        calls["count"] += 1
        raise ValueError("bad request")

    monkeypatch.setattr(llm.time, "sleep", lambda _: None)
    with pytest.raises(ValueError):
        llm._with_retries(operation)
    assert calls["count"] == 1


def test_malformed_json_is_not_retried(monkeypatch):
    class Message:
        content = "not-json"

    class Choice:
        message = Message()

    class Response:
        choices = [Choice()]

    class Completions:
        calls = 0

        def create(self, **kwargs):
            self.calls += 1
            return Response()

    completions = Completions()

    class Chat:
        def __init__(self):
            self.completions = completions

    class Client:
        chat = Chat()

    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = Client.chat

    import sys
    import types
    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=FakeOpenAI))
    monkeypatch.setattr(llm, "PROVIDER", "openai")
    with pytest.raises(json.JSONDecodeError):
        llm.complete_json("system", "user")
    assert completions.calls == 1

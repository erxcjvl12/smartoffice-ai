"""使用真实 OpenAI SDK + 本地 MockTransport；不读取真实密钥，不连接数据库或供应商。"""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from openai import AsyncOpenAI
from pydantic import ValidationError

from app.api.deps import get_current_user
from app.api.v1 import chat
from app.core.config import Settings, settings
from app.db.session import get_db
from app.main import app
from app.services import deepseek_service as deepseek


@pytest.fixture
def offline_config(monkeypatch):
    monkeypatch.setattr(settings, "DEEPSEEK_API_KEY", "test-only-key")
    monkeypatch.setattr(settings, "DEEPSEEK_MODEL", "deepseek-flash")
    monkeypatch.setattr(settings, "DEEPSEEK_REASONING_MODEL", "deepseek-v4-pro")


@pytest.fixture
def sdk_transport(monkeypatch, offline_config):
    def install(handler):
        transport = httpx.MockTransport(handler)
        client = AsyncOpenAI(
            api_key="test-only-key", base_url="https://deepseek.test",
            max_retries=0, http_client=httpx.AsyncClient(transport=transport),
        )
        monkeypatch.setattr(deepseek, "create_client", lambda: client)
        return client
    return install


def sse_response(chunks):
    data = "".join("data: " + json.dumps({
        "id": "test", "object": "chat.completion.chunk", "created": 0,
        "model": "deepseek-flash", "choices": [chunk] if chunk else [],
    }) + "\n\n" for chunk in chunks)
    return httpx.Response(200, text=data + "data: [DONE]\n\n", headers={"content-type": "text/event-stream"})


@pytest.mark.parametrize("mode,model,thinking", [
    ("quick", "deepseek-flash", "disabled"), ("deep", "deepseek-v4-pro", "enabled"),
])
async def test_sdk_stream_payload_and_reasoning(sdk_transport, mode, model, thinking):
    requests = []

    def handler(request):
        requests.append(json.loads(request.content))
        assert request.url.path == "/chat/completions"
        return sse_response([
            {"index": 0, "delta": {"reasoning_content": "分析"}, "finish_reason": None},
            {"index": 0, "delta": {"content": "你好"}, "finish_reason": None},
            {"index": 0, "delta": {}, "finish_reason": "stop"},
            None,
        ])

    client = sdk_transport(handler)
    result = [event async for event in deepseek.stream_events([{"role": "user", "content": "你好"}], mode=mode)]
    assert result == [{"r": "分析"}, {"c": "你好"}]
    assert requests[0]["model"] == model
    assert requests[0]["thinking"] == {"type": thinking}
    assert requests[0]["reasoning_effort"] == ("high" if mode == "deep" else "none")
    assert requests[0]["max_tokens"] == settings.DEEPSEEK_MAX_TOKENS
    assert client.is_closed()


@pytest.mark.parametrize("status,hint", [(401, "无效"), (402, "余额"), (429, "频繁"), (503, "暂时不可用")])
async def test_provider_errors_never_expose_body(sdk_transport, status, hint):
    sdk_transport(lambda request: httpx.Response(status, json={"error": {"message": "secret-in-provider-body"}}))
    result = [event async for event in deepseek.stream_events([{"role": "user", "content": "test"}])]
    assert hint in result[0]["e"]
    assert "secret-in-provider-body" not in str(result)


@pytest.mark.parametrize("error,hint", [(httpx.ConnectError, "无法连接"), (httpx.ReadTimeout, "超时")])
async def test_network_errors(sdk_transport, error, hint):
    def handler(request):
        raise error("private network error", request=request)
    sdk_transport(handler)
    result = [event async for event in deepseek.stream_events([{"role": "user", "content": "test"}])]
    assert hint in result[0]["e"]


async def test_output_limit_is_not_success(sdk_transport):
    sdk_transport(lambda request: sse_response([
        {"index": 0, "delta": {"content": "partial"}, "finish_reason": "length"},
    ]))
    result = [event async for event in deepseek.stream_events([{"role": "user", "content": "test"}])]
    assert result[0] == {"c": "partial"}
    assert "上限" in result[1]["e"]


@pytest.mark.parametrize("chunks", [[], [
    {"index": 0, "delta": {"content": "半段回答"}, "finish_reason": None},
], [
    {"index": 0, "delta": {}, "finish_reason": "stop"},
]])
async def test_incomplete_or_empty_provider_stream_is_not_success(sdk_transport, chunks):
    sdk_transport(lambda request: sse_response(chunks))
    result = [event async for event in deepseek.stream_events([{"role": "user", "content": "test"}])]
    assert "不完整" in result[-1]["e"]


async def test_cancel_is_propagated(sdk_transport):
    def handler(request):
        raise asyncio.CancelledError()
    client = sdk_transport(handler)
    with pytest.raises(asyncio.CancelledError):
        _ = [event async for event in deepseek.stream_events([{"role": "user", "content": "test"}])]
    assert client.is_closed()


@pytest.fixture
def isolated_dependencies():
    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=42)
    app.dependency_overrides[get_db] = lambda: None
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)


async def test_missing_key_rejected_before_attachment_lookup(client, isolated_dependencies, monkeypatch):
    monkeypatch.setattr(settings, "DEEPSEEK_API_KEY", "")
    resolver = AsyncMock()
    monkeypatch.setattr(chat, "_resolve_attachments", resolver)
    response = await client.post("/api/v1/chat/completions", json={"messages": [{"role": "user", "content": "你好"}]})
    assert response.status_code == 503
    assert "DEEPSEEK_API_KEY" in response.json()["message"]
    resolver.assert_not_called()


async def test_unsupported_model_rejected(client, isolated_dependencies, offline_config):
    response = await client.post("/api/v1/chat/completions", json={
        "messages": [{"role": "user", "content": "test"}], "model": "qwen-max",
    })
    assert response.status_code == 400


async def test_status_reports_configuration_without_claiming_verified(client, isolated_dependencies, offline_config):
    response = await client.get("/api/v1/chat/status")
    assert response.status_code == 200
    assert response.json()["data"]["configured"] is True
    assert response.json()["data"]["verified"] is False
    assert "test-only-key" not in response.text


async def test_route_sse_framing_and_system_prompt(client, isolated_dependencies, sdk_transport):
    captured = []
    def handler(request):
        captured.append(json.loads(request.content))
        return sse_response([{ "index": 0, "delta": {"content": "回答"}, "finish_reason": "stop" }])
    sdk_transport(handler)
    response = await client.post("/api/v1/chat/completions", json={
        "messages": [{"role": "user", "content": "问题"}], "model": "deepseek-v3",
    })
    assert response.headers["content-type"].startswith("text/event-stream")
    assert 'data: {"c": "回答"}\n\n' in response.text
    assert response.text.endswith("data: [DONE]\n\n")
    assert captured[0]["model"] == "deepseek-flash"
    assert captured[0]["messages"][0]["role"] == "system"


async def test_error_stream_has_no_done(client, isolated_dependencies, sdk_transport):
    sdk_transport(lambda request: httpx.Response(402, json={"error": {"message": "private"}}))
    response = await client.post("/api/v1/chat/completions", json={"messages": [{"role": "user", "content": "问题"}]})
    assert '"e"' in response.text
    assert "[DONE]" not in response.text


@pytest.mark.parametrize("messages", [[], [{"role": "tool", "content": "test"}], [{"role": "user", "content": ""}]])
def test_invalid_history_is_rejected(messages):
    with pytest.raises(ValidationError):
        chat.ChatRequest(messages=messages)


def test_old_model_configuration_migrates():
    config = Settings(_env_file=None, APP_SECRET_KEY="x" * 32, DEEPSEEK_MODEL="deepseek-chat")
    assert config.DEEPSEEK_MODEL == "deepseek-flash"

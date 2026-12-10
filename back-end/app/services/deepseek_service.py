"""DeepSeek Chat Completions：模型映射、思考模式和可安全展示的流式事件。"""
from typing import AsyncIterator, Literal

from loguru import logger
from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI

from app.core.config import settings
from app.core.exceptions import BadRequestException, ServiceUnavailableException

Mode = Literal["quick", "deep"]


def ensure_configured() -> None:
    if not settings.DEEPSEEK_API_KEY.strip():
        raise ServiceUnavailableException(
            "DeepSeek 尚未配置，请在后端 .env 中填写 DEEPSEEK_API_KEY 并重启服务。"
        )


def resolve_model(model: str | None, mode: Mode | None = None) -> tuple[str, Mode]:
    aliases = {
        "deepseek-v3": settings.DEEPSEEK_MODEL,
        "deepseek-chat": settings.DEEPSEEK_MODEL,
        "deepseek-r1": settings.DEEPSEEK_REASONING_MODEL,
        "deepseek-reasoner": settings.DEEPSEEK_REASONING_MODEL,
    }
    selected = aliases.get(model, model) if model else (
        settings.DEEPSEEK_REASONING_MODEL if mode == "deep" else settings.DEEPSEEK_MODEL
    )
    if selected not in {"deepseek-flash", "deepseek-v4-pro"}:
        raise BadRequestException("当前仅支持 DeepSeek Flash 和 DeepSeek V4 Pro。")
    effective_mode = mode or (
        "deep" if model in {"deepseek-r1", "deepseek-reasoner", "deepseek-v4-pro"} else "quick"
    )
    return selected, effective_mode


def create_client() -> AsyncOpenAI:
    ensure_configured()
    return AsyncOpenAI(
        api_key=settings.DEEPSEEK_API_KEY.strip(),
        base_url=settings.DEEPSEEK_BASE_URL.rstrip("/"),
        timeout=settings.DEEPSEEK_TIMEOUT,
        max_retries=settings.DEEPSEEK_MAX_RETRIES,
    )


def public_error(exc: Exception) -> str:
    """不向浏览器或日志输出供应商响应体、请求头或密钥。"""
    if isinstance(exc, APITimeoutError):
        return "DeepSeek 响应超时，请稍后重试。"
    if isinstance(exc, APIConnectionError):
        return "无法连接 DeepSeek，请检查后端网络后重试。"
    if isinstance(exc, APIStatusError):
        return {
            400: "DeepSeek 拒绝了请求，请缩短对话或附件内容后重试。",
            401: "DeepSeek API Key 无效或已失效，请更新后端配置并重启服务。",
            402: "DeepSeek 账户余额不足，请充值后重试。",
            403: "DeepSeek 拒绝访问，请检查 API Key 权限。",
            404: "DeepSeek 模型或接口地址不可用，请检查后端配置。",
            422: "DeepSeek 请求参数不受支持，请检查模型配置。",
            429: "DeepSeek 请求过于频繁，请稍后重试。",
        }.get(exc.status_code, "DeepSeek 服务暂时不可用，请稍后重试。")
    return "DeepSeek 服务暂时不可用，请稍后重试。"


async def stream_events(
    messages: list[dict], model: str | None = None, mode: Mode | None = None,
) -> AsyncIterator[dict[str, str]]:
    model_name, effective_mode = resolve_model(model, mode)
    thinking = effective_mode == "deep"
    finished = False
    has_content = False
    try:
        # 每个请求拥有并关闭自己的客户端及响应流，取消请求时同样释放连接。
        async with create_client() as client:
            stream = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                stream=True,
                max_tokens=settings.DEEPSEEK_MAX_TOKENS,
                reasoning_effort=settings.DEEPSEEK_REASONING_EFFORT if thinking else "none",
                extra_body={"thinking": {"type": "enabled" if thinking else "disabled"}},
            )
            async with stream:
                async for chunk in stream:
                    if not chunk.choices:
                        continue
                    choice = chunk.choices[0]
                    delta = choice.delta
                    reasoning = getattr(delta, "reasoning_content", None)
                    if reasoning:
                        yield {"r": reasoning}
                    if delta.content:
                        has_content = True
                        yield {"c": delta.content}
                    if choice.finish_reason == "stop":
                        finished = True
                    if getattr(delta, "refusal", None) or choice.finish_reason == "content_filter":
                        yield {"e": "DeepSeek 无法回答该请求，请调整内容后重试。"}
                        return
                    if choice.finish_reason == "length":
                        yield {"e": "回答已达到输出长度上限，请缩小问题范围或调整 DEEPSEEK_MAX_TOKENS。"}
                        return
            if not finished or not has_content:
                yield {"e": "DeepSeek 响应不完整或答案为空，请重试。"}
    except Exception as exc:
        logger.warning(
            "DeepSeek request failed: type={} status={}",
            type(exc).__name__, getattr(exc, "status_code", None),
        )
        yield {"e": public_error(exc)}

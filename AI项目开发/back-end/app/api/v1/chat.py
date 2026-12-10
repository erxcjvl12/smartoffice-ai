"""DeepSeek AI 聊天 — SSE 流式端点"""
import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from loguru import logger
from app.core.config import settings

router = APIRouter(prefix="/chat", tags=["AI dialogue"])

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL,
        )
    return _client


class ChatRequest(BaseModel):
    messages: list[dict[str, str]] = Field(..., description="messages")
    model: str | None = Field(default=None)


async def _stream(messages: list[dict[str, str]], model: str | None = None):
    """SSE 事件生成器"""
    model_name = model or settings.DEEPSEEK_MODEL
    try:
        stream = await _get_client().chat.completions.create(
            model=model_name,
            messages=messages,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield f"data: {json.dumps({'c': delta.content})}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        logger.error(f"DeepSeek stream error: {e}")
        yield f"data: {json.dumps({'e': str(e)})}\n\n"


@router.post("/completions", summary="streaming chat")
async def chat_completions(body: ChatRequest):
    return StreamingResponse(
        _stream(body.messages, body.model),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
